export type ArchivedDocument = {
  id: string;
  fileName: string;
  size: number;
  uploadedAt: string;
  customer: string;
  region: string;
  dataUrl?: string;
};

const ARCHIVE_STORAGE_KEY = 'p2tl-excel-archive';

export const getArchivedDocuments = (): ArchivedDocument[] => {
  if (typeof window === 'undefined') return [];
  try {
    return JSON.parse(window.localStorage.getItem(ARCHIVE_STORAGE_KEY) || '[]') as ArchivedDocument[];
  } catch {
    return [];
  }
};

const readAsDataUrl = (file: File) => new Promise<string>((resolve, reject) => {
  const reader = new FileReader();
  reader.onload = () => resolve(String(reader.result));
  reader.onerror = () => reject(reader.error);
  reader.readAsDataURL(file);
});

/** Saves one latest XLSX document per inspection ID. A matching ID is replaced. */
export const archiveExcelDocuments = async (id: string, files: File[], customer: string, region: string) => {
  if (typeof window === 'undefined' || !id) return;
  // An inspection ID represents one archived record: if several XLSX files are
  // selected in a submission, the last one is the newest version for that ID.
  const excelFiles = files.filter((file) => file.name.toLowerCase().endsWith('.xlsx')).slice(-1);
  if (!excelFiles.length) return;
  const existing = getArchivedDocuments();
  const additions: ArchivedDocument[] = [];
  for (const file of excelFiles) {
    let dataUrl: string | undefined;
    // Keep normal-sized files downloadable while avoiding localStorage quota errors.
    if (file.size <= 3 * 1024 * 1024) {
      try { dataUrl = await readAsDataUrl(file); } catch { dataUrl = undefined; }
    }
    additions.push({ id, fileName: file.name, size: file.size, uploadedAt: new Date().toISOString(), customer, region, dataUrl });
  }
  const replaced = existing.filter((item) => !additions.some((addition) => addition.id === item.id));
  try { window.localStorage.setItem(ARCHIVE_STORAGE_KEY, JSON.stringify([...replaced, ...additions])); } catch {
    // If a browser quota is reached, retain the searchable metadata without file payloads.
    const metadataOnly = [...replaced, ...additions].map(({ dataUrl: _dataUrl, ...item }) => item);
    window.localStorage.setItem(ARCHIVE_STORAGE_KEY, JSON.stringify(metadataOnly));
  }
};

export const removeArchivedDocument = (id: string) => {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(ARCHIVE_STORAGE_KEY, JSON.stringify(getArchivedDocuments().filter((item) => item.id !== id)));
};
