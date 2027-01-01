import React from 'react';
import type { DatasetView, ProvinceRecord, TitleEntry, TitlesPayload } from '../types';

interface TitleInspectorProps {
  provinceId: number | null;
  province: ProvinceRecord | null;
  titlesData: TitlesPayload | null;
  datasetView: DatasetView;
  focusedTitleKey: string | null;
  onSelectTitleKey: (key: string, tier: string) => void;
}

const SHIFTED_TIER_LABELS: Record<string, string> = {
  c: 'Barony / County (c_)',
  d: 'County (d_)',
  k: 'Duchy (k_)',
  e: 'Kingdom (e_)',
  h: 'Empire / Hegemony (h_)',
};

const BASELINE_TIER_LABELS: Record<string, string> = {
  b: 'Barony (b_)',
  c: 'County (c_)',
  d: 'Duchy (d_)',
  k: 'Kingdom (k_)',
  e: 'Empire (e_)',
  h: 'Hegemony (h_)',
};

export const TitleInspector: React.FC<TitleInspectorProps> = ({
  provinceId,
  province,
  titlesData,
  datasetView,
  focusedTitleKey,
  onSelectTitleKey,
}) => {
  if (!provinceId || !province || !titlesData) {
    return (
      <div className="inspector-body">
        <div className="card">
          <div className="card-header">
            <span className="card-label">Cartographic Inspector</span>
          </div>
          <p style={{ color: '#9aa5b4', lineHeight: 1.55 }}>
            Click any landable province on the map (or search above) to inspect its shifted{' '}
            <code>b_/c_/d_/k_/e_/h_</code> hierarchy, cultural names, 867 holding type,{' '}
            <code>based_on</code> provenance, and <code>tarraconian_hre</code> historicity audit.
          </p>
        </div>
      </div>
    );
  }

  const pool = datasetView === 'shifted' ? titlesData.shifted : titlesData.baseline;

  const rawChain: [string, string | null][] =
    datasetView === 'shifted'
      ? [
          ['c', province.c],
          ['d', province.d],
          ['k', province.k],
          ['e', province.e],
          ['h', province.h],
        ]
      : [
          ['b', province.b],
          ['c', province.mpeC],
          ['d', province.mpeD],
          ['k', province.mpeK],
          ['e', province.mpeE],
          ['h', province.mpeH],
        ];

  const chainEntries: { tier: string; key: string }[] = rawChain.flatMap(([tier, key]) =>
    key ? [{ tier, key }] : []
  );

  const activeKey =
    (focusedTitleKey && pool[focusedTitleKey] ? focusedTitleKey : null) ??
    chainEntries[0]?.key ??
    null;

  const activeTitle: TitleEntry | null = activeKey ? pool[activeKey] ?? null : null;
  const cnEntries = Object.entries(activeTitle?.cn ?? {});

  // Build parent-only chain strictly above activeTitle
  const parentEntries: { tier: string; key: string }[] = [];
  let cursorParent = activeTitle?.parent ?? null;
  const visited = new Set<string>();
  while (cursorParent && !visited.has(cursorParent)) {
    visited.add(cursorParent);
    const pEntry = pool[cursorParent];
    const pTier = pEntry?.tier ?? cursorParent.split('_')[0];
    parentEntries.push({ tier: pTier, key: cursorParent });
    cursorParent = pEntry?.parent ?? null;
  }

  // Direct children under activeTitle (capital pinned first if present)
  const directChildren = (activeTitle?.children ?? [])
    .map((childKey) => {
      const entry = pool[childKey];
      return {
        key: childKey,
        tier: entry?.tier ?? childKey.split('_')[0],
        name: entry?.name ?? childKey,
        isCapital: activeTitle?.capital === childKey,
        holding867: entry?.holding867,
      };
    })
    .sort((a, b) => {
      if (a.isCapital !== b.isCapital) return a.isCapital ? -1 : 1;
      return a.name.localeCompare(b.name);
    });

  const tierLabel = (tier: string) =>
    datasetView === 'shifted'
      ? SHIFTED_TIER_LABELS[tier] ?? tier
      : BASELINE_TIER_LABELS[tier] ?? tier;

  return (
    <div className="inspector-panel">
      {/* Header Card */}
      <div className="inspector-header">
        <div className="card">
          <div className="card-header">
            <span className="card-label">
              Province #{provinceId} · {province.l ? 'Landable' : 'Sea / Impassable'}
            </span>
            <span className={`pill ${province.hld === 'unsettled_holding' ? 'warn' : 'ok'}`}>
              {province.hld}
            </span>
          </div>
          <div className="title-heading">{activeTitle?.name ?? province.n}</div>
          <div className="title-key">
            {activeKey ?? province.n}
            {activeTitle?.isTrueHeg && (
              <span className="pill gold" style={{ marginLeft: 8 }}>
                True Hegemony
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="inspector-body">
        {/* De Jure Parent Chain */}
      <div className="card">
        <div className="card-header">
          <span className="card-label">
            De Jure Parents ({datasetView === 'shifted' ? 'MPE 867 Shifted' : 'MPE 1.21.2 Baseline'})
          </span>
        </div>
        {parentEntries.length === 0 ? (
          <div style={{ color: '#6e7a8a', fontSize: 12 }}>Top-level title (no de jure parent).</div>
        ) : (
          <div className="chain-list">
            {parentEntries.map(({ tier, key }) => {
              const entry = pool[key];
              return (
                <button
                  key={key}
                  type="button"
                  className="chain-btn"
                  onClick={() => onSelectTitleKey(key, tier)}
                >
                  <div>
                    <div style={{ fontWeight: 600 }}>{entry?.name ?? key}</div>
                    <div className="title-key">{key}</div>
                  </div>
                  <span className="pill">{tierLabel(tier)}</span>
                </button>
              );
            })}
          </div>
        )}
      </div>

      {/* Direct Child Titles */}
      {directChildren.length > 0 && (
        <div className="card">
          <div className="card-header">
            <span className="card-label">Direct De Jure Titles ({directChildren.length})</span>
          </div>
          <div className="chain-list" style={{ maxHeight: 220, overflowY: 'auto' }}>
            {directChildren.map((child) => (
              <button
                key={child.key}
                type="button"
                className="chain-btn"
                onClick={() => onSelectTitleKey(child.key, child.tier)}
              >
                <div>
                  <div style={{ fontWeight: 600 }}>
                    {child.name}
                    {child.isCapital && (
                      <span className="pill gold" style={{ marginLeft: 6 }}>
                        Capital
                      </span>
                    )}
                  </div>
                  <div className="title-key">{child.key}</div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 4, flexShrink: 0 }}>
                  <span className="pill">
                    {datasetView === 'shifted' && activeTitle?.tier === 'd' && child.tier === 'c'
                      ? 'Barony (c_)'
                      : tierLabel(child.tier)}
                  </span>
                  {datasetView === 'shifted' && activeTitle?.tier === 'd' && child.holding867 && (
                    <span className={`pill ${child.holding867 === 'unsettled_holding' ? 'warn' : 'ok'}`}>
                      {child.holding867}
                    </span>
                  )}
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Cultural Names */}
      <div className="card">
        <div className="card-header">
          <span className="card-label">Cultural Names ({cnEntries.length})</span>
        </div>
        {cnEntries.length === 0 ? (
          <div style={{ color: '#6e7a8a', fontSize: 12 }}>No cultural name overrides defined.</div>
        ) : (
          <div className="cn-list">
            {cnEntries.map(([nl, val]) => (
              <div key={nl} className="cn-chip">
                <span>{nl.replace(/^name_list_/, '')}:</span>
                {val}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Provenance (based_on) */}
      {activeTitle?.basedOn && (
        <div className="card">
          <div className="card-header">
            <span className="card-label">Title Provenance (based_on)</span>
            <span className="pill gold">{activeTitle.auditStatus ?? 'draft'}</span>
          </div>
          <div className="kv-grid">
            <div className="kv-k">MPE Source</div>
            <div className="kv-v">
              <code>{activeTitle.basedOn.mpeTitles.join(', ') || '—'}</code>
            </div>
            <div className="kv-k">867 Entity</div>
            <div className="kv-v">{activeTitle.basedOn.historicalEntity}</div>
            <div className="kv-k">Entity Type</div>
            <div className="kv-v">{activeTitle.basedOn.historicalType}</div>
            <div className="kv-k">Notes</div>
            <div className="kv-v">{activeTitle.basedOn.notes}</div>
          </div>
        </div>
      )}

      {/* 867 Historicity (tarraconian_hre cross-check) */}
      {activeTitle?.historicity867 && (
        <div className="card">
          <div className="card-header">
            <span className="card-label">867 Historicity Audit</span>
            <span
              className={`pill ${
                activeTitle.historicity867.anachronismType === 'attested_pre_867' ? 'ok' : 'warn'
              }`}
            >
              {activeTitle.historicity867.anachronismType}
            </span>
          </div>
          <div className="kv-grid">
            <div className="kv-k">Audit Match</div>
            <div className="kv-v">
              <code>{activeTitle.historicity867.match ?? 'unmatched_mpe_province'}</code>
            </div>
            <div className="kv-k">Historical 867</div>
            <div className="kv-v">
              {activeTitle.historicity867.isHistorical867 === null
                ? 'Unverified'
                : activeTitle.historicity867.isHistorical867
                  ? 'Yes'
                  : 'No (Post-867)'}
            </div>
            <div className="kv-k">First Mention</div>
            <div className="kv-v">{activeTitle.historicity867.firstMentionYear ?? 'Unknown'}</div>
            {activeTitle.historicity867.pre867Names.length > 0 && (
              <>
                <div className="kv-k">Pre-867 Names</div>
                <div className="kv-v">{activeTitle.historicity867.pre867Names.join(', ')}</div>
              </>
            )}
            {activeTitle.historicity867.replacementApplied && (
              <>
                <div className="kv-k">Replacement</div>
                <div className="kv-v">{activeTitle.historicity867.replacementApplied}</div>
              </>
            )}
            {activeTitle.historicity867.exceptionReason && (
              <>
                <div className="kv-k">Exception</div>
                <div className="kv-v">{activeTitle.historicity867.exceptionReason}</div>
              </>
            )}
          </div>
        </div>
      )}
      </div>
    </div>
  );
};
