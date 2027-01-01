import React, { useEffect, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import type { FilterSpecification, MapLayerMouseEvent, MapMouseEvent } from 'maplibre-gl';
import maplibreWorkerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import { Protocol } from 'pmtiles';
import 'maplibre-gl/dist/maplibre-gl.css';

maplibregl.setWorkerUrl(new URL(maplibreWorkerUrl, window.location.href).href);
import type {
  DatasetView,
  MapMode,
  ProvinceRecord,
  ProvincesPayload,
  TitlesPayload,
} from '../types';

interface MapViewportProps {
  provincesData: ProvincesPayload | null;
  titlesData: TitlesPayload | null;
  mapMode: MapMode;
  datasetView: DatasetView;
  selectedProvinceId: number | null;
  selectedTitleKey: string | null;
  focusProvinceId: number | null;
  onHoverProvince: (pid: number | null) => void;
  onSelectProvince: (pid: number | null) => void;
}

const SOURCE_ID = 'mpe-vector';
const WATER_COLOR = '#0c1824';
const IMPASSABLE_COLOR = '#1e222a';

const HOLDING_COLORS: Record<string, [number, number, number]> = {
  castle_holding: [176, 134, 72],
  city_holding: [72, 148, 196],
  church_holding: [158, 108, 184],
  tribal_holding: [130, 102, 74],
  nomad_holding: [198, 168, 86],
  herder_holding: [148, 166, 94],
  temple_citadel_holding: [194, 114, 152],
  unsettled_holding: [64, 74, 82],
};

const HISTORICITY_COLORS: Record<string, [number, number, number]> = {
  attested_pre_867: [52, 168, 112],
  unmatched_mpe_province: [78, 92, 112],
  post_867_eponym: [204, 76, 76],
  renamed_post_867: [214, 136, 58],
  modern_anachronism: [188, 52, 92],
  early_modern_foundation: [196, 86, 64],
  high_late_medieval_attestation: [196, 158, 66],
  fictional_placeholder: [146, 72, 168],
  unattested_indigenous_or_minor: [108, 132, 146],
};

let pmtilesRegistered = false;
function ensurePmtilesProtocol() {
  if (pmtilesRegistered) return;
  const protocol = new Protocol();
  maplibregl.addProtocol('pmtiles', protocol.tile);
  pmtilesRegistered = true;
}

function rgbToHex(r: number, g: number, b: number): string {
  return `#${((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1)}`;
}

function hashColor(key: string): [number, number, number] {
  let h = 2166136261;
  for (let i = 0; i < key.length; i++) {
    h ^= key.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return [
    70 + ((h >>> 0) % 150),
    70 + ((h >>> 8) % 150),
    70 + ((h >>> 16) % 150),
  ];
}

function getProvinceColorHex(
  prov: ProvinceRecord,
  titlesData: TitlesPayload,
  mapMode: MapMode,
  datasetView: DatasetView
): string {
  if (mapMode === 'holding') {
    const [r, g, b] = HOLDING_COLORS[prov.hld] ?? [100, 100, 100];
    return rgbToHex(r, g, b);
  }
  if (mapMode === 'historicity') {
    const [r, g, b] = HISTORICITY_COLORS[prov.hist] ?? [110, 120, 130];
    return rgbToHex(r, g, b);
  }

  const titlePool = datasetView === 'shifted' ? titlesData.shifted : titlesData.baseline;
  let tkey: string | null = null;
  if (datasetView === 'shifted') {
    tkey = prov[mapMode];
  } else {
    const mapBaseline: Record<'c' | 'd' | 'k' | 'e' | 'h', string | null> = {
      c: prov.mpeC,
      d: prov.mpeD,
      k: prov.mpeK,
      e: prov.mpeE,
      h: prov.mpeH ?? prov.mpeE,
    };
    tkey = mapBaseline[mapMode];
  }

  if (!tkey) return IMPASSABLE_COLOR;
  const entry = titlePool[tkey];
  if (entry?.color) {
    if (mapMode === 'h' && entry.isTrueHeg) {
      return rgbToHex(
        Math.min(255, entry.color[0] + 25),
        Math.min(255, entry.color[1] + 20),
        Math.max(0, entry.color[2] - 10)
      );
    }
    return rgbToHex(entry.color[0], entry.color[1], entry.color[2]);
  }
  const [r, g, b] = hashColor(tkey);
  return rgbToHex(r, g, b);
}

function getBorderSameFlag(mapMode: MapMode, datasetView: DatasetView): string | null {
  if (mapMode === 'holding') return 'sld';
  if (mapMode === 'historicity') return 'sst';
  if (mapMode === 'c') return null; // every land edge is a distinct barony/county border
  if (datasetView === 'shifted') {
    if (mapMode === 'd') return 'sd';
    if (mapMode === 'k') return 'sk';
    if (mapMode === 'e') return 'se';
    if (mapMode === 'h') return 'sh';
  } else {
    if (mapMode === 'd') return 'md';
    if (mapMode === 'k') return 'mk';
    if (mapMode === 'e') return 'me';
    if (mapMode === 'h') return 'mh';
  }
  return null;
}

function getSelectionBorderFilter(
  selectedTitleKey: string | null,
  selectedProvinceId: number | null,
  selectedPids: number[],
  datasetView: DatasetView
): FilterSpecification {
  if (selectedPids.length === 0) {
    return ['==', ['get', 'a'], -1]; // match nothing
  }
  if (selectedPids.length === 1) {
    const pid = selectedPids[0];
    return ['!=', ['==', ['get', 'a'], pid], ['==', ['get', 'b'], pid]];
  }
  if (selectedTitleKey && datasetView === 'shifted') {
    const tier = selectedTitleKey.split('_')[0];
    if (tier === 'd' || tier === 'k' || tier === 'e' || tier === 'h') {
      return [
        '!=',
        ['==', ['get', `a${tier}`], selectedTitleKey],
        ['==', ['get', `b${tier}`], selectedTitleKey],
      ];
    }
  }
  if (selectedTitleKey && selectedPids.length > 0) {
    return [
      '!=',
      ['in', ['get', 'a'], ['literal', selectedPids]],
      ['in', ['get', 'b'], ['literal', selectedPids]],
    ];
  }
  if (selectedProvinceId !== null) {
    return [
      '!=',
      ['==', ['get', 'a'], selectedProvinceId],
      ['==', ['get', 'b'], selectedProvinceId],
    ];
  }
  return ['==', ['get', 'a'], -1];
}

export const MapViewport: React.FC<MapViewportProps> = ({
  provincesData,
  titlesData,
  mapMode,
  datasetView,
  selectedProvinceId,
  selectedTitleKey,
  focusProvinceId,
  onHoverProvince,
  onSelectProvince,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const centroidsRef = useRef<Record<string, [number, number]> | null>(null);
  const hoveredPidRef = useRef<number | null>(null);
  const prevSelectedPidsRef = useRef<number[]>([]);
  const onHoverRef = useRef(onHoverProvince);
  const onSelectRef = useRef(onSelectProvince);

  const [mapReady, setMapReady] = useState(false);
  const [mapError, setMapError] = useState<string | null>(null);

  useEffect(() => {
    onHoverRef.current = onHoverProvince;
  }, [onHoverProvince]);

  useEffect(() => {
    onSelectRef.current = onSelectProvince;
  }, [onSelectProvince]);

  // Load precomputed province lon/lat centroids for instant search-to-focus
  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}data/centroids.json`)
      .then((r) => r.json())
      .then((data: Record<string, [number, number]>) => {
        centroidsRef.current = data;
      })
      .catch(() => {
        // Non-fatal: search still selects without panning
      });
  }, []);

  // 1. Initialize MapLibre GL map with PMTiles vector source once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    ensurePmtilesProtocol();

    const baseUrl = new URL(import.meta.env.BASE_URL, window.location.href);
    const pmtilesUrl = `pmtiles://${new URL('data/provinces.pmtiles', baseUrl).href}`;

    const map = new maplibregl.Map({
      container: containerRef.current,
      renderWorldCopies: false,
      attributionControl: false,
      minZoom: 0.5,
      maxZoom: 9.0,
      center: [-7, 21],
      zoom: 1.5,
      maxBounds: [
        [-180, -67],
        [180, 67],
      ],
      style: {
        version: 8,
        sources: {
          [SOURCE_ID]: {
            type: 'vector',
            url: pmtilesUrl,
            minzoom: 0,
            maxzoom: 6,
          },
        },
        layers: [
          {
            id: 'background',
            type: 'background',
            paint: {
              'background-color': WATER_COLOR,
            },
          },
          {
            id: 'provinces-fill',
            type: 'fill',
            source: SOURCE_ID,
            'source-layer': 'provinces',
            paint: {
              'fill-color': ['coalesce', ['feature-state', 'c'], IMPASSABLE_COLOR],
              'fill-opacity': 1,
              'fill-antialias': true,
            },
          },
          {
            id: 'provinces-selected-tint',
            type: 'fill',
            source: SOURCE_ID,
            'source-layer': 'provinces',
            paint: {
              'fill-color': '#ffe880',
              'fill-opacity': ['case', ['boolean', ['feature-state', 'sel'], false], 0.22, 0],
              'fill-antialias': false,
            },
          },
          {
            id: 'provinces-hover-tint',
            type: 'fill',
            source: SOURCE_ID,
            'source-layer': 'provinces',
            paint: {
              'fill-color': '#ffffff',
              'fill-opacity': ['case', ['boolean', ['feature-state', 'hov'], false], 0.14, 0],
              'fill-antialias': false,
            },
          },
          {
            id: 'borders-hairline',
            type: 'line',
            source: SOURCE_ID,
            'source-layer': 'borders',
            minzoom: 2.2,
            filter: ['all', ['==', ['get', 'co'], 0], ['==', ['get', 'se'], 1]],
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
            },
            paint: {
              'line-color': 'rgba(12, 16, 22, 0.26)',
              'line-width': ['interpolate', ['linear'], ['zoom'], 2.2, 0.25, 4.5, 0.55, 7, 0.9],
            },
          },
          {
            id: 'borders-group',
            type: 'line',
            source: SOURCE_ID,
            'source-layer': 'borders',
            filter: ['all', ['==', ['get', 'co'], 0], ['==', ['get', 'se'], 0]],
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
            },
            paint: {
              'line-color': 'rgba(10, 12, 16, 0.85)',
              'line-width': ['interpolate', ['linear'], ['zoom'], 0, 0.5, 3, 1.1, 6, 1.8],
            },
          },
          {
            id: 'borders-coast',
            type: 'line',
            source: SOURCE_ID,
            'source-layer': 'borders',
            filter: ['==', ['get', 'co'], 1],
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
            },
            paint: {
              'line-color': 'rgba(6, 10, 16, 0.92)',
              'line-width': ['interpolate', ['linear'], ['zoom'], 0, 0.7, 3, 1.25, 6, 2.0],
            },
          },
          {
            id: 'borders-selected',
            type: 'line',
            source: SOURCE_ID,
            'source-layer': 'borders',
            filter: ['==', ['get', 'a'], -1],
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
            },
            paint: {
              'line-color': '#ffe070',
              'line-width': ['interpolate', ['linear'], ['zoom'], 0, 1.8, 4, 2.6, 7, 3.4],
            },
          },
        ],
      },
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');

    map.on('style.load', () => {
      setMapReady(true);
    });

    map.on('error', (e) => {
      const msg = e?.error?.message ?? 'MapLibre rendering error';
      console.error('[MapViewport]', e);
      setMapError(msg);
    });

    map.on('mousemove', 'provinces-fill', (e: MapLayerMouseEvent) => {
      const feat = e.features?.[0];
      const pid = typeof feat?.id === 'number' ? feat.id : null;
      map.getCanvas().style.cursor = pid ? 'pointer' : '';

      if (hoveredPidRef.current !== pid) {
        if (hoveredPidRef.current !== null) {
          map.setFeatureState(
            { source: SOURCE_ID, sourceLayer: 'provinces', id: hoveredPidRef.current },
            { hov: false }
          );
        }
        hoveredPidRef.current = pid;
        if (pid !== null) {
          map.setFeatureState(
            { source: SOURCE_ID, sourceLayer: 'provinces', id: pid },
            { hov: true }
          );
        }
        onHoverRef.current(pid);
      }
    });

    map.on('mouseleave', 'provinces-fill', () => {
      map.getCanvas().style.cursor = '';
      if (hoveredPidRef.current !== null) {
        map.setFeatureState(
          { source: SOURCE_ID, sourceLayer: 'provinces', id: hoveredPidRef.current },
          { hov: false }
        );
        hoveredPidRef.current = null;
      }
      onHoverRef.current(null);
    });

    map.on('click', (e: MapMouseEvent) => {
      const hits = map.queryRenderedFeatures(e.point, { layers: ['provinces-fill'] });
      const pid = typeof hits[0]?.id === 'number' ? hits[0].id : null;
      onSelectRef.current(pid);
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // 2. Push province fill colors via feature-state & update tier-aware border filters
  useEffect(() => {
    const map = mapRef.current;
    if (!mapReady || !map || !provincesData || !titlesData) return;

    for (const [pidStr, prov] of Object.entries(provincesData.provinces)) {
      if (prov.l !== 1 || prov.hld === 'water_or_impassable') continue;
      const pid = Number(pidStr);
      if (pid <= 0 || pid >= 32768) continue;
      const color = getProvinceColorHex(prov, titlesData, mapMode, datasetView);
      map.setFeatureState(
        { source: SOURCE_ID, sourceLayer: 'provinces', id: pid },
        { c: color }
      );
    }

    const sameFlag = getBorderSameFlag(mapMode, datasetView);
    if (sameFlag) {
      map.setFilter('borders-hairline', ['all', ['==', ['get', 'co'], 0], ['==', ['get', sameFlag], 1]]);
      map.setFilter('borders-group', ['all', ['==', ['get', 'co'], 0], ['==', ['get', sameFlag], 0]]);
    } else {
      // Barony / County (c_) mode: every internal land edge is a group border
      map.setFilter('borders-hairline', ['==', ['get', 'co'], -1]);
      map.setFilter('borders-group', ['==', ['get', 'co'], 0]);
    }
  }, [mapReady, provincesData, titlesData, mapMode, datasetView]);

  // 3. Update selected province/title highlight & crisp gold perimeter outline
  useEffect(() => {
    const map = mapRef.current;
    if (!mapReady || !map || !provincesData) return;

    // Clear previous selection feature-state
    for (const pid of prevSelectedPidsRef.current) {
      map.setFeatureState(
        { source: SOURCE_ID, sourceLayer: 'provinces', id: pid },
        { sel: false }
      );
    }

    const nextSelected: number[] = [];
    if (selectedTitleKey) {
      for (const [pidStr, prov] of Object.entries(provincesData.provinces)) {
        if (prov.l !== 1 || prov.hld === 'water_or_impassable') continue;
        const matches =
          datasetView === 'shifted'
            ? prov.c === selectedTitleKey ||
              prov.d === selectedTitleKey ||
              prov.k === selectedTitleKey ||
              prov.e === selectedTitleKey ||
              prov.h === selectedTitleKey
            : prov.b === selectedTitleKey ||
              prov.mpeC === selectedTitleKey ||
              prov.mpeD === selectedTitleKey ||
              prov.mpeK === selectedTitleKey ||
              prov.mpeE === selectedTitleKey ||
              prov.mpeH === selectedTitleKey;
        if (matches) nextSelected.push(Number(pidStr));
      }
    } else if (selectedProvinceId !== null) {
      nextSelected.push(selectedProvinceId);
    }

    for (const pid of nextSelected) {
      map.setFeatureState(
        { source: SOURCE_ID, sourceLayer: 'provinces', id: pid },
        { sel: true }
      );
    }
    prevSelectedPidsRef.current = nextSelected;

    map.setFilter(
      'borders-selected',
      getSelectionBorderFilter(selectedTitleKey, selectedProvinceId, nextSelected, datasetView)
    );
  }, [mapReady, provincesData, datasetView, selectedProvinceId, selectedTitleKey]);

  // 4. Pan/zoom to focused province from search
  useEffect(() => {
    const map = mapRef.current;
    if (!focusProvinceId || !map || !centroidsRef.current) return;
    const coord = centroidsRef.current[String(focusProvinceId)];
    if (!coord) return;
    map.flyTo({
      center: coord,
      zoom: Math.max(map.getZoom(), 4.2),
      duration: 450,
    });
  }, [focusProvinceId]);

  return (
    <div className="map-stage">
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
      {!mapReady && (
        <div className="loading-overlay">
          <div>MPE 867 Cartographic Atlas</div>
          <div style={{ fontSize: 12, color: mapError ? '#f6c478' : '#9aa5b4', fontFamily: 'sans-serif' }}>
            {mapError ? `Error: ${mapError}` : 'Loading vector tiles (provinces.pmtiles)...'}
          </div>
        </div>
      )}
    </div>
  );
};
