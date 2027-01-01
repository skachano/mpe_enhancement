import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Compass, Search } from 'lucide-react';
import { MapViewport } from './components/MapViewport';
import { TitleInspector } from './components/TitleInspector';
import type {
  DatasetView,
  MapManifest,
  MapMode,
  ProvincesPayload,
  ProvinceRecord,
  TitlesPayload,
} from './types';

type TierMode = 'c' | 'd' | 'k' | 'e' | 'h';
const TIER_MODES: ReadonlySet<string> = new Set<TierMode>(['c', 'd', 'k', 'e', 'h']);

function getTitleKeyForTier(
  prov: ProvinceRecord | null | undefined,
  tier: string,
  datasetView: DatasetView
): string | null {
  if (!prov) return null;
  if (datasetView === 'shifted') {
    if (tier === 'c' || tier === 'd' || tier === 'k' || tier === 'e' || tier === 'h') {
      return prov[tier];
    }
    return prov.c;
  }
  if (tier === 'b') return prov.b;
  if (tier === 'c') return prov.mpeC;
  if (tier === 'd') return prov.mpeD;
  if (tier === 'k') return prov.mpeK;
  if (tier === 'e') return prov.mpeE;
  if (tier === 'h') return prov.mpeH ?? prov.mpeE;
  return prov.mpeC ?? prov.b;
}

const MAP_MODES: { id: MapMode; label: string }[] = [
  { id: 'c', label: 'Barony (c_)' },
  { id: 'd', label: 'County (d_)' },
  { id: 'k', label: 'Duchy (k_)' },
  { id: 'e', label: 'Kingdom (e_)' },
  { id: 'h', label: 'Empire / Heg (h_)' },
  { id: 'holding', label: '867 Holding' },
  { id: 'historicity', label: '867 Historicity' },
];

export const App: React.FC = () => {
  const [manifest, setManifest] = useState<MapManifest | null>(null);
  const [provincesData, setProvincesData] = useState<ProvincesPayload | null>(null);
  const [titlesData, setTitlesData] = useState<TitlesPayload | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [mapMode, setMapMode] = useState<MapMode>('e');
  const [datasetView, setDatasetView] = useState<DatasetView>('shifted');
  const [hoveredPid, setHoveredPid] = useState<number | null>(null);
  const [selectedPid, setSelectedPid] = useState<number | null>(null);
  const [focusPid, setFocusPid] = useState<number | null>(null);
  const [focusedTitleKey, setFocusedTitleKey] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    const base = import.meta.env.BASE_URL;
    Promise.all([
      fetch(`${base}data/manifest.json`).then((r) => r.json()),
      fetch(`${base}data/provinces.json`).then((r) => r.json()),
      fetch(`${base}data/titles.json`).then((r) => r.json()),
    ])
      .then(([m, p, t]: [MapManifest, ProvincesPayload, TitlesPayload]) => {
        setManifest(m);
        setProvincesData(p);
        setTitlesData(t);
      })
      .catch((err) => {
        setLoadError(String(err));
      });
  }, []);

  const handleSelectProvince = useCallback(
    (pid: number | null) => {
      setSelectedPid(pid);
      if (pid === null || !provincesData) {
        setFocusedTitleKey(null);
        return;
      }
      const prov = provincesData.provinces[String(pid)];
      const tier = TIER_MODES.has(mapMode) ? mapMode : 'c';
      setFocusedTitleKey(getTitleKeyForTier(prov, tier, datasetView));
    },
    [provincesData, mapMode, datasetView]
  );

  const handleChangeMapMode = useCallback(
    (nextMode: MapMode) => {
      setMapMode(nextMode);
      if (selectedPid !== null && provincesData && TIER_MODES.has(nextMode)) {
        const prov = provincesData.provinces[String(selectedPid)];
        setFocusedTitleKey(getTitleKeyForTier(prov, nextMode, datasetView));
      }
    },
    [selectedPid, provincesData, datasetView]
  );

  // Index titleKey -> first provinceId for instant search & child-title jumping
  const titleToProvince = useMemo(() => {
    const map = new Map<string, number>();
    if (!provincesData) return map;
    for (const [pidStr, p] of Object.entries(provincesData.provinces)) {
      if (!p.l) continue;
      const pid = Number(pidStr);
      for (const key of [p.c, p.d, p.k, p.e, p.h, p.b, p.mpeC, p.mpeD, p.mpeK, p.mpeE, p.mpeH]) {
        if (key && !map.has(key)) map.set(key, pid);
      }
    }
    return map;
  }, [provincesData]);

  const handleSelectTitleFromChain = useCallback(
    (key: string, tier: string) => {
      setFocusedTitleKey(key);
      if (tier === 'b') {
        setMapMode('c');
      } else if (TIER_MODES.has(tier)) {
        setMapMode(tier as MapMode);
      }
      // Keep selectedPid aligned if drilling into a sibling child title
      if (provincesData) {
        const curProv = selectedPid !== null ? provincesData.provinces[String(selectedPid)] : null;
        const belongsToCur =
          curProv &&
          (datasetView === 'shifted'
            ? [curProv.c, curProv.d, curProv.k, curProv.e, curProv.h].includes(key)
            : [curProv.b, curProv.mpeC, curProv.mpeD, curProv.mpeK, curProv.mpeE, curProv.mpeH].includes(key));
        if (!belongsToCur) {
          const targetPid = titleToProvince.get(key);
          if (targetPid !== undefined) {
            setSelectedPid(targetPid);
          }
        }
      }
    },
    [provincesData, selectedPid, datasetView, titleToProvince]
  );

  const searchResults = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q || !titlesData) return [];
    const pool = datasetView === 'shifted' ? titlesData.shifted : titlesData.baseline;
    const hits: { key: string; name: string; tier: string; pid: number }[] = [];

    // Direct province ID lookup
    if (/^\d+$/.test(q) && provincesData?.provinces[q]) {
      const p = provincesData.provinces[q];
      hits.push({
        key: p.c ?? p.b ?? `#${q}`,
        name: `${p.n} (Province #${q})`,
        tier: 'prov',
        pid: Number(q),
      });
    }

    for (const entry of Object.values(pool)) {
      if (hits.length >= 25) break;
      const matchKey = entry.key.toLowerCase().includes(q);
      const matchName = entry.name.toLowerCase().includes(q);
      const matchCn = Object.values(entry.cn).some((v) => v.toLowerCase().includes(q));
      if (matchKey || matchName || matchCn) {
        const pid = titleToProvince.get(entry.key);
        if (pid) {
          hits.push({ key: entry.key, name: entry.name, tier: entry.tier, pid });
        }
      }
    }
    return hits;
  }, [searchQuery, titlesData, datasetView, provincesData, titleToProvince]);

  const hoveredProv =
    hoveredPid && provincesData ? provincesData.provinces[String(hoveredPid)] ?? null : null;
  const selectedProv =
    selectedPid && provincesData ? provincesData.provinces[String(selectedPid)] ?? null : null;

  const hoverTitleName = useMemo(() => {
    if (!hoveredProv || !titlesData) return null;
    if (!hoveredProv.l) return `${hoveredProv.n} (Sea / Impassable)`;
    const pool = datasetView === 'shifted' ? titlesData.shifted : titlesData.baseline;
    const tier = TIER_MODES.has(mapMode) ? mapMode : 'c';
    const key = getTitleKeyForTier(hoveredProv, tier, datasetView);
    return (key && pool[key]?.name) || hoveredProv.n;
  }, [hoveredProv, titlesData, datasetView, mapMode]);

  const activeSelectedTitleKey = useMemo(() => {
    if (focusedTitleKey) return focusedTitleKey;
    if (!selectedProv) return null;
    const tier = TIER_MODES.has(mapMode) ? mapMode : 'c';
    return getTitleKeyForTier(selectedProv, tier, datasetView);
  }, [focusedTitleKey, selectedProv, mapMode, datasetView]);

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <Compass size={18} color="#d4af6a" />
          <span className="brand-title">MPE 867: Baronies as Counties</span>
          <span className="brand-sub">CK3 1.21.1 Cartographic Inspector</span>
        </div>

        <div className="mode-bar">
          {MAP_MODES.map((m) => (
            <button
              key={m.id}
              type="button"
              className={`mode-btn ${mapMode === m.id ? 'active' : ''}`}
              onClick={() => handleChangeMapMode(m.id)}
            >
              {m.label}
            </button>
          ))}
        </div>

        <div className="dataset-toggle" role="group" aria-label="Dataset View">
          <button
            type="button"
            className={datasetView === 'shifted' ? 'active' : ''}
            onClick={() => setDatasetView('shifted')}
          >
            867 Shifted
          </button>
          <button
            type="button"
            className={datasetView === 'baseline' ? 'active' : ''}
            onClick={() => setDatasetView('baseline')}
          >
            MPE Baseline
          </button>
        </div>
      </header>

      <main className="map-stage">
        {loadError ? (
          <div className="loading-overlay">Error loading map data: {loadError}</div>
        ) : (
          <MapViewport
            provincesData={provincesData}
            titlesData={titlesData}
            mapMode={mapMode}
            datasetView={datasetView}
            selectedProvinceId={selectedPid}
            selectedTitleKey={activeSelectedTitleKey}
            focusProvinceId={focusPid}
            onHoverProvince={setHoveredPid}
            onSelectProvince={handleSelectProvince}
          />
        )}

        {hoveredPid && hoveredProv && (
          <div className="hover-hud">
            <div className="hover-hud-title">{hoverTitleName}</div>
            <div className="hover-hud-meta">
              #{hoveredPid} · {hoveredProv.c ?? hoveredProv.n}
              {hoveredProv.l ? ` · ${hoveredProv.hld}` : ''}
            </div>
            {hoveredProv.l === 1 && (
              <div className="hover-hud-meta">
                {hoveredProv.d ?? '—'} → {hoveredProv.k ?? '—'} → {hoveredProv.e ?? '—'} →{' '}
                {hoveredProv.h ?? '—'}
              </div>
            )}
          </div>
        )}
      </main>

      <aside className="sidebar">
        <div className="search-box">
          <div className="search-input-wrap">
            <Search size={14} color="#9aa5b4" />
            <input
              type="text"
              placeholder="Search title key, English/cultural name, or province ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          {searchResults.length > 0 && (
            <div className="search-results">
              {searchResults.map((hit) => (
                <button
                  key={`${hit.key}-${hit.pid}`}
                  type="button"
                  className="search-result-item"
                  onClick={() => {
                    setSelectedPid(hit.pid);
                    setFocusPid(hit.pid);
                    setFocusedTitleKey(hit.tier === 'prov' ? null : hit.key);
                    if (hit.tier === 'b') {
                      setMapMode('c');
                    } else if (TIER_MODES.has(hit.tier)) {
                      setMapMode(hit.tier as MapMode);
                    }
                    setSearchQuery('');
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600 }}>{hit.name}</div>
                    <div className="title-key">{hit.key}</div>
                  </div>
                  <span className="pill">{hit.tier}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <TitleInspector
          provinceId={selectedPid}
          province={selectedProv}
          titlesData={titlesData}
          datasetView={datasetView}
          focusedTitleKey={focusedTitleKey}
          onSelectTitleKey={handleSelectTitleFromChain}
        />

        <footer className="stats-footer">
          <span>
            {manifest
              ? `${manifest.landableProvinces.toLocaleString()} landable provinces`
              : 'Loading...'}
          </span>
          <span>
            {manifest ? `${manifest.shiftedTitleCount.toLocaleString()} shifted titles` : ''}
          </span>
        </footer>
      </aside>
    </div>
  );
};

export default App;
