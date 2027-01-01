export type MapMode =
  | 'c'
  | 'd'
  | 'k'
  | 'e'
  | 'h'
  | 'holding'
  | 'historicity';

export type DatasetView = 'shifted' | 'baseline';

export interface MapManifest {
  generatedAt: string;
  mapWidth: number;
  mapHeight: number;
  totalProvinces: number;
  landableProvinces: number;
  mpeTitleCount: number;
  shiftedTitleCount: number;
  provenanceFilesLoaded: number;
  tarraconianAuditsLoaded: number;
  tarraconianMatchedProvinces: number;
}

export interface ProvinceRecord {
  n: string; // definition.csv name
  l: number; // 1 = landable, 0 = sea/impassable
  b: string | null;
  c: string | null;
  d: string | null;
  k: string | null;
  e: string | null;
  h: string | null;
  mpeC: string | null;
  mpeD: string | null;
  mpeK: string | null;
  mpeE: string | null;
  mpeH: string | null;
  hld: string;
  hist: string;
  aud: string;
}

export interface ProvincesPayload {
  rgbToId: [number, number, number, number][];
  provinces: Record<string, ProvinceRecord>;
}

export interface BasedOnProvenance {
  mpeTitles: string[];
  historicalEntity: string;
  historicalType: string;
  sources: string[];
  notes: string;
}

export interface Historicity867 {
  match: string | null;
  anachronismType: string;
  isHistorical867: boolean | null;
  firstMentionYear: number | null;
  pre867Names: string[];
  replacementApplied?: string | null;
  exceptionReason?: string | null;
  sourceUrl: string | null;
}

export interface TitleEntry {
  key: string;
  tier: string;
  name: string;
  color: [number, number, number];
  parent: string | null;
  capital?: string | null;
  children?: string[];
  provinceId?: number;
  baronyKey?: string;
  holding867?: string;
  isTitular?: boolean;
  cn: Record<string, string>;
  isTrueHeg?: boolean;
  sourceFile?: string;
  basedOn?: BasedOnProvenance;
  historicity867?: Historicity867 | null;
  auditStatus?: string;
}

export interface TitlesPayload {
  shifted: Record<string, TitleEntry>;
  baseline: Record<string, TitleEntry>;
}
