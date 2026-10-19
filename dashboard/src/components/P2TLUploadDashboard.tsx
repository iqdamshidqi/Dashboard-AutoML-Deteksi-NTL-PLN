import React, { ChangeEvent, DragEvent, useRef, useState } from 'react';
import { useRouter } from 'next/router';
import { PLNLogo, PLNAccentStripe } from './PLNLogo';
import { archiveExcelDocuments } from '../services/archive';
import {
  AlertCircle,
  Activity,
  BarChart3,
  Bell,
  BookOpen,
  CalendarDays,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  Clock3,
  FileImage,
  FileSpreadsheet,
  FileText,
  HelpCircle,
  Home,
  Inbox,
  LayoutDashboard,
  ListChecks,
  MapPinned,
  Map,
  Menu,
  MoreHorizontal,
  PieChart,
  Search,
  Settings,
  ShieldCheck,
  Trash2,
  UploadCloud,
  UsersRound,
  X,
  Zap,
  type LucideIcon
} from 'lucide-react';

type IconType = LucideIcon;

type UploadFile = {
  id: string;
  file: File;
  status: 'Menunggu' | 'Gagal';
  error?: string;
};

type FormState = {
  ntl: string;
  date: string;
  customer: string;
  address: string;
  region: string;
  violation: string;
  notes: string;
};

const initialForm: FormState = {
  ntl: '',
  date: '',
  customer: '',
  address: '',
  region: '',
  violation: '',
  notes: ''
};

type NavItem = { label: string; icon: LucideIcon; active?: boolean; href?: string };
type NavGroup = { label: string; items: NavItem[] };

const navGroups: NavGroup[] = [
  {
    label: 'Utama',
    items: [{ label: 'Dashboard Analitik', icon: LayoutDashboard, href: '/analitik' }]
  },
  {
    label: 'Analitik',
    items: [
      { label: 'Target Operasi', icon: Activity, href: '/analitik?tab=OPERASIONAL' },
      { label: 'Peta Geospasial', icon: Map, href: '/analitik?tab=GIS' },
      { label: 'Pemantauan Drift', icon: BarChart3, href: '/analitik?tab=MLOPS' },
      { label: 'Eksplorasi Data', icon: PieChart, href: '/analitik?tab=EDA' }
    ]
  },
  {
    label: 'P2TL',
    items: [
      { label: 'Upload Data', icon: UploadCloud, active: true, href: '/' },
      { label: 'Arsip & Dokumen', icon: Inbox, href: '/arsip' }
    ]
  }
];

const kpis = [
  { label: 'NTL diterbitkan bulan ini', value: '248', helper: 'Jumlah NTL baru', icon: ClipboardList, tone: 'navy' },
  { label: 'Pemeriksaan selesai', value: '184', helper: '74% dari NTL terbit', icon: CheckCircle2, tone: 'green' },
  { label: 'Data diunggah', value: '162', helper: 'Dokumen terkonfirmasi', icon: UploadCloud, tone: 'cyan' },
  { label: 'Belum diunggah', value: '64', helper: 'Perlu ditindaklanjuti', icon: Clock3, tone: 'yellow' }
];

const recentUploads = [
  { id: 'NTL-2025-00248', time: '12 Jun 2025, 10:24 WIB', status: 'Berhasil', tone: 'success' },
  { id: 'NTL-2025-00243', time: '12 Jun 2025, 09:17 WIB', status: 'Diproses', tone: 'warning' },
  { id: 'NTL-2025-00239', time: '11 Jun 2025, 16:42 WIB', status: 'Gagal', tone: 'danger' },
  { id: 'NTL-2025-00231', time: '11 Jun 2025, 14:05 WIB', status: 'Berhasil', tone: 'success' }
];

const ntlRows = [
  { ntl: 'NTL-2025-00248', customer: 'Pelanggan 8841•••', region: 'UP3 Bandung', date: '12 Jun 2025', status: 'Siap diperiksa', tone: 'info' },
  { ntl: 'NTL-2025-00243', customer: 'Pelanggan 7510•••', region: 'UP3 Cimahi', date: '12 Jun 2025', status: 'Siap diperiksa', tone: 'info' },
  { ntl: 'NTL-2025-00239', customer: 'Pelanggan 2138•••', region: 'UP3 Bandung', date: '11 Jun 2025', status: 'Menunggu', tone: 'warning' },
  { ntl: 'NTL-2025-00231', customer: 'Pelanggan 6012•••', region: 'UP3 Garut', date: '10 Jun 2025', status: 'Siap diperiksa', tone: 'info' },
  { ntl: 'NTL-2025-00227', customer: 'Pelanggan 5314•••', region: 'UP3 Sumedang', date: '9 Jun 2025', status: 'Menunggu', tone: 'warning' },
  { ntl: 'NTL-2025-00221', customer: 'Pelanggan 7109•••', region: 'UP3 Bandung', date: '8 Jun 2025', status: 'Siap diperiksa', tone: 'info' },
  { ntl: 'NTL-2025-00217', customer: 'Pelanggan 2166•••', region: 'UP3 Cimahi', date: '7 Jun 2025', status: 'Siap diperiksa', tone: 'info' },
  { ntl: 'NTL-2025-00212', customer: 'Pelanggan 8082•••', region: 'UP3 Garut', date: '7 Jun 2025', status: 'Menunggu', tone: 'warning' }
];

const formatFileSize = (size: number) => {
  if (size < 1024 * 1024) return `${Math.max(1, Math.round(size / 1024))} KB`;
  return `${(size / (1024 * 1024)).toFixed(1)} MB`;
};

const getFileIcon = (name: string): IconType => {
  const extension = name.split('.').pop()?.toLowerCase();
  if (extension === 'jpg' || extension === 'jpeg' || extension === 'png') return FileImage;
  if (extension === 'xlsx') return FileSpreadsheet;
  return FileText;
};

const StatusBadge = ({ label, tone }: { label: string; tone: 'success' | 'warning' | 'danger' | 'info' }) => (
  <span className={`status-badge status-${tone}`}>
    {tone === 'success' && <CheckCircle2 size={13} aria-hidden="true" />}
    {tone === 'warning' && <Clock3 size={13} aria-hidden="true" />}
    {tone === 'danger' && <AlertCircle size={13} aria-hidden="true" />}
    {tone === 'info' && <ShieldCheck size={13} aria-hidden="true" />}
    {label}
  </span>
);

const FieldLabel = ({ children, required, hint, htmlFor }: { children: React.ReactNode; required?: boolean; hint?: string; htmlFor: string }) => (
  <label className="field-label" htmlFor={htmlFor}>
    <span>{children}{required && <span className="required-mark" aria-hidden="true">*</span>}</span>
    {hint && <span className="field-hint">{hint}</span>}
  </label>
);

export const P2TLUploadDashboard: React.FC = () => {
  const router = useRouter();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [form, setForm] = useState<FormState>(initialForm);
  const [documentType, setDocumentType] = useState('');
  const [errors, setErrors] = useState<Partial<Record<keyof FormState, string>>>({});
  const [files, setFiles] = useState<UploadFile[]>([]);
  const [notice, setNotice] = useState<{ type: 'success' | 'error' | 'info'; message: string } | null>(null);
  const [page, setPage] = useState(1);
  const [tableQuery, setTableQuery] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const totalUpload = 184;
  const summary = { success: 162, processing: 14, failed: 8 };
  const summaryGradient = `conic-gradient(var(--color-success) 0 88%, var(--color-warning) 88% 95.6%, var(--color-danger) 95.6% 100%)`;
  const filteredRows = ntlRows.filter((row) => `${row.ntl} ${row.customer} ${row.region}`.toLowerCase().includes(tableQuery.toLowerCase()));
  const totalPages = Math.max(1, Math.ceil(filteredRows.length / 4));
  const visibleRows = filteredRows.slice((page - 1) * 4, page * 4);

  const updateForm = (key: keyof FormState, value: string) => {
    setForm((current) => ({ ...current, [key]: value }));
    if (errors[key]) setErrors((current) => ({ ...current, [key]: undefined }));
  };

  const selectNtl = (ntl: string) => {
    const row = ntlRows.find((item) => item.ntl === ntl);
    setForm((current) => ({ ...current, ntl, customer: row?.customer || current.customer, region: row?.region || current.region }));
    setErrors((current) => ({ ...current, ntl: undefined, customer: undefined, region: undefined }));
  };

  const addFiles = (incoming: File[]) => {
    const next: UploadFile[] = incoming.map((file) => {
      const extension = file.name.split('.').pop()?.toLowerCase();
      const accepted = ['jpg', 'jpeg', 'png', 'pdf', 'xlsx'].includes(extension || '');
      if (!accepted) {
        return { id: `${file.name}-${file.lastModified}`, file, status: 'Gagal', error: 'Format belum didukung. Gunakan JPG, PNG, PDF, atau XLSX.' };
      }
      if (file.size > 10 * 1024 * 1024) {
        return { id: `${file.name}-${file.lastModified}`, file, status: 'Gagal', error: `Ukuran ${formatFileSize(file.size)} melebihi batas 10 MB.` };
      }
      return { id: `${file.name}-${file.lastModified}`, file, status: 'Menunggu' };
    });
    setFiles((current) => [...current, ...next]);
  };

  const handleFiles = (event: ChangeEvent<HTMLInputElement>) => {
    addFiles(Array.from(event.target.files || []));
    event.target.value = '';
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    addFiles(Array.from(event.dataTransfer.files));
  };

  const removeFile = (id: string) => setFiles((current) => current.filter((item) => item.id !== id));

  const validateForm = () => {
    const nextErrors: Partial<Record<keyof FormState, string>> = {};
    if (!form.ntl) nextErrors.ntl = 'Pilih nomor NTL yang valid.';
    if (!form.date) nextErrors.date = 'Tanggal pemeriksaan wajib diisi.';
    if (!form.customer) nextErrors.customer = 'Cari dan pilih pelanggan.';
    if (!form.address) nextErrors.address = 'Alamat pemeriksaan wajib diisi.';
    if (!form.region) nextErrors.region = 'Pilih wilayah pemeriksaan.';
    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!validateForm()) {
      setNotice({ type: 'error', message: 'Lengkapi field wajib sebelum melanjutkan.' });
      return;
    }
    if (!documentType) {
      setNotice({ type: 'error', message: 'Pilih jenis dokumen sebelum menambahkan file.' });
      return;
    }
    if (files.length === 0) {
      setNotice({ type: 'error', message: 'Tambahkan minimal satu file pemeriksaan.' });
      return;
    }
    if (files.some((item) => item.status === 'Gagal')) {
      setNotice({ type: 'error', message: 'Perbaiki file yang gagal sebelum mengirim data.' });
      return;
    }
    await archiveExcelDocuments(form.ntl, files.map((item) => item.file), form.customer, form.region);
    setNotice({ type: 'success', message: 'Data berhasil disimpan. Dokumen XLSX tersedia di Arsip & Dokumen.' });
  };

  return (
    <div className="p2tl-shell">
      <button className={`mobile-overlay ${sidebarOpen ? 'is-visible' : ''}`} aria-label="Tutup menu" onClick={() => setSidebarOpen(false)} />

      <aside className={`app-sidebar ${sidebarOpen ? 'is-open' : ''}`} aria-label="Navigasi utama">
        <div className="sidebar-brand">
          <PLNLogo composition="sekunder" size="md" subtext="UID JAWA BARAT" />
          <button className="icon-button sidebar-close" aria-label="Tutup menu" onClick={() => setSidebarOpen(false)}><X size={18} /></button>
        </div>
        <div className="sidebar-context">
          <span className="context-dot" />
          <span>Portal Petugas P2TL</span>
        </div>
        <nav className="sidebar-nav">
          {navGroups.map((group) => (
            <div className="nav-group" key={group.label}>
              <div className="nav-group-label">{group.label}</div>
              {group.items.map((item) => {
                const Icon = item.icon;
                return (
                  <button key={item.label} className={`nav-item ${item.active ? 'is-active' : ''}`} disabled={!item.href} title={!item.href ? 'Belum tersedia dalam prototipe' : undefined} onClick={() => { setSidebarOpen(false); if (item.href) router.push(item.href); }}>
                    <Icon size={17} strokeWidth={item.active ? 2.4 : 2} />
                    <span>{item.label}</span>
                    {item.active && <span className="nav-active-dot" aria-hidden="true" />}
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="sidebar-help-icon"><HelpCircle size={17} /></div>
          <div><strong>Butuh bantuan?</strong><span>Buka panduan petugas</span></div>
          <ChevronRight size={16} className="sidebar-footer-arrow" />
        </div>
      </aside>

      <div className="app-main">
        <header className="page-header">
          <div className="header-left">
            <button className="icon-button mobile-menu" aria-label="Buka menu" onClick={() => setSidebarOpen(true)}><Menu size={21} /></button>
            <div className="breadcrumbs"><Home size={14} /><span>Beranda</span><ChevronRight size={14} /><span>P2TL</span><ChevronRight size={14} /><strong>Upload Data</strong></div>
            <div className="page-title-row"><div><h1>Upload Data Pemeriksaan P2TL</h1><p>Kelola data pemeriksaan dan dokumen pendukung NTL secara terstruktur.</p></div></div>
          </div>
          <div className="header-actions">
            <button className="header-action" aria-label="Notifikasi"><Bell size={18} /><span className="notification-dot" /></button>
            <button className="header-action" aria-label="Bantuan"><HelpCircle size={18} /></button>
            <div className="profile-menu"><div className="avatar">AR</div><div className="profile-copy"><strong>Andi Rahmat</strong><span>Petugas P2TL</span></div><ChevronDown size={15} /></div>
          </div>
        </header>

        <main className="page-content">
          <div className="prototype-banner"><AlertCircle size={16} /><span><strong>Mode prototipe.</strong> Angka, NTL, dan aktivitas di halaman ini adalah data contoh untuk evaluasi alur.</span><button aria-label="Tutup informasi" onClick={(event) => event.currentTarget.parentElement?.remove()}><X size={15} /></button></div>

          <section className="kpi-grid" aria-label="Ringkasan KPI">
            {kpis.map((kpi) => { const Icon = kpi.icon; return <article className="kpi-card" key={kpi.label}><div className={`kpi-icon tone-${kpi.tone}`}><Icon size={19} /></div><div className="kpi-copy"><span>{kpi.label}</span><strong>{kpi.value}</strong><small>{kpi.helper}</small></div></article>; })}
          </section>

          <div className="workspace-grid">
            <section className="surface-card inspection-card">
              <CardHeading number="1" icon={ClipboardList} title="Informasi Pemeriksaan" description="Hubungkan pemeriksaan dengan NTL dan pelanggan yang tepat." />
              <form onSubmit={handleSubmit} noValidate>
                <div className="form-grid">
                  <div className="form-field">
                    <FieldLabel required htmlFor="ntl">Nomor NTL</FieldLabel>
                    <select id="ntl" value={form.ntl} onChange={(e) => selectNtl(e.target.value)} className={errors.ntl ? 'has-error' : ''} aria-invalid={Boolean(errors.ntl)}>
                      <option value="">Pilih nomor NTL</option>{ntlRows.map((row) => <option key={row.ntl}>{row.ntl}</option>)}
                    </select>
                    {errors.ntl && <FieldError message={errors.ntl} />}
                  </div>
                  <div className="form-field">
                    <FieldLabel required htmlFor="inspection-date">Tanggal Pemeriksaan</FieldLabel>
                    <div className="input-with-icon"><CalendarDays size={16} /><input id="inspection-date" type="date" value={form.date} onChange={(e) => updateForm('date', e.target.value)} className={errors.date ? 'has-error' : ''} aria-invalid={Boolean(errors.date)} /></div>
                    {errors.date && <FieldError message={errors.date} />}
                  </div>
                  <div className="form-field form-field-wide">
                    <FieldLabel required htmlFor="customer">ID Pelanggan / Nama</FieldLabel>
                    <div className="input-with-icon"><Search size={16} /><input id="customer" type="text" list="customer-options" value={form.customer} onChange={(e) => updateForm('customer', e.target.value)} placeholder="Cari ID pelanggan atau nama pelanggan" className={errors.customer ? 'has-error' : ''} aria-invalid={Boolean(errors.customer)} /><datalist id="customer-options">{ntlRows.map((row) => <option key={row.ntl} value={row.customer} />)}</datalist></div>
                    {errors.customer && <FieldError message={errors.customer} />}
                  </div>
                  <div className="form-field form-field-wide"><FieldLabel required htmlFor="address" hint="Tulis alamat lokasi pemeriksaan secara lengkap">Alamat Pemeriksaan</FieldLabel><textarea id="address" rows={2} value={form.address} onChange={(e) => updateForm('address', e.target.value)} placeholder="Contoh: Jl. Asia Afrika No. 12, Bandung" className={errors.address ? 'has-error' : ''} aria-invalid={Boolean(errors.address)} />{errors.address && <FieldError message={errors.address} />}</div>
                  <div className="form-field"><FieldLabel required htmlFor="region">Wilayah</FieldLabel><select id="region" value={form.region} onChange={(e) => updateForm('region', e.target.value)} className={errors.region ? 'has-error' : ''} aria-invalid={Boolean(errors.region)}><option value="">Pilih wilayah kerja</option><option>UP3 Bandung</option><option>UP3 Cimahi</option><option>UP3 Garut</option><option>UP3 Sumedang</option></select>{errors.region && <FieldError message={errors.region} />}</div>
                  <div className="form-field"><FieldLabel htmlFor="violation">Jenis Pelanggaran (Indikasi)</FieldLabel><select id="violation" value={form.violation} onChange={(e) => updateForm('violation', e.target.value)}><option value="">Pilih indikasi bila relevan</option><option>Pelanggaran pemakaian tenaga listrik</option><option>Pengukuran tidak sesuai</option><option>Penyalahgunaan sambungan</option><option>Lainnya</option></select></div>
                  <div className="form-field form-field-wide"><FieldLabel htmlFor="notes" hint={`${form.notes.length}/500 karakter`}>Keterangan</FieldLabel><textarea id="notes" rows={3} maxLength={500} value={form.notes} onChange={(e) => updateForm('notes', e.target.value)} placeholder="Tambahkan konteks pemeriksaan bila diperlukan." /></div>
                </div>
                <p className="required-note"><span className="required-mark">*</span> Field wajib diisi</p>
              </form>
            </section>

            <section className="surface-card upload-card">
              <CardHeading number="2" icon={UploadCloud} title="Upload Data & Dokumen" description="Pilih jenis dokumen lalu tambahkan satu atau beberapa file." />
              <div className="form-field"><FieldLabel required htmlFor="document-type">Jenis Dokumen</FieldLabel><select id="document-type" value={documentType} onChange={(e) => setDocumentType(e.target.value)}><option value="">Pilih jenis dokumen</option><option>Foto pemeriksaan</option><option>Berita Acara P2TL</option><option>Dokumen pendukung</option><option>Rekap XLSX</option></select></div>
              <div className="dropzone" onDragOver={(event) => event.preventDefault()} onDrop={handleDrop} role="region" aria-label="Area upload file">
                <div className="dropzone-icon"><UploadCloud size={24} /></div><strong>Drag &amp; drop file di sini</strong><span>atau</span><button type="button" className="button button-secondary" onClick={() => fileInputRef.current?.click()}><UploadCloud size={15} /> Pilih File</button><input ref={fileInputRef} type="file" multiple accept=".jpg,.jpeg,.png,.pdf,.xlsx" onChange={handleFiles} hidden /><small>Format: JPG, PNG, PDF, XLSX · Maksimal 10 MB per file</small>
              </div>
              {files.length > 0 && <div className="file-list" aria-live="polite"><div className="file-list-heading">File dipilih <span>{files.length}</span></div>{files.map((item) => { const Icon = getFileIcon(item.file.name); return <div className="file-row" key={item.id}><div className="file-type-icon"><Icon size={16} /></div><div className="file-details"><strong>{item.file.name}</strong><span>{item.file.name.split('.').pop()?.toUpperCase()} · {formatFileSize(item.file.size)}</span>{item.error && <em>{item.error}</em>}</div><span className={`file-status ${item.status === 'Gagal' ? 'is-failed' : ''}`}>{item.status}</span><button type="button" onClick={() => removeFile(item.id)} className="icon-button danger-icon" aria-label={`Hapus ${item.file.name}`}><Trash2 size={16} /></button></div>; })}</div>}
              <div className="upload-actions"><button type="button" className="button button-tertiary" onClick={() => { setForm(initialForm); setDocumentType(''); setFiles([]); setErrors({}); setNotice(null); }}>Batal</button><button type="button" className="button button-primary" onClick={handleSubmit} disabled={files.some((item) => item.status === 'Gagal')}><UploadCloud size={16} /> Simpan &amp; Upload</button></div>
              {notice && <div className={`inline-notice notice-${notice.type}`} role="status"><span>{notice.type === 'error' ? <AlertCircle size={16} /> : notice.type === 'success' ? <CheckCircle2 size={16} /> : <ShieldCheck size={16} />}</span><span>{notice.message}</span></div>}
            </section>

            <div className="side-stack">
              <section className="surface-card guide-card"><CardHeading icon={BookOpen} title="Panduan Upload" description="Checklist sebelum data dikirim." compact /><ul className="guide-list"><li><span><Check size={14} /></span>Pastikan data pemeriksaan sesuai dengan NTL.</li><li><span><Check size={14} /></span>Pastikan foto jelas dan relevan.</li><li><span><Check size={14} /></span>Pastikan berita acara wajib telah disertakan.</li><li><span><Check size={14} /></span>Periksa kembali data sebelum menyimpan.</li></ul><a href="#panduan" className="guide-link">Lihat Panduan Lengkap <ChevronRight size={14} /></a></section>
              <section className="surface-card recent-card"><div className="card-heading compact-heading"><div className="heading-icon tone-cyan"><Clock3 size={17} /></div><div><h2>Upload Terbaru</h2><p>Aktivitas terakhir</p></div><button className="icon-button more-button" aria-label="Opsi upload terbaru"><MoreHorizontal size={18} /></button></div><div className="recent-list">{recentUploads.map((item) => <div className="recent-item" key={item.id}><div><strong>{item.id}</strong><span>{item.time}</span></div><StatusBadge label={item.status} tone={item.tone as 'success' | 'warning' | 'danger'} /></div>)}</div><a href="#aktivitas" className="view-all-link">Lihat semua aktivitas <ChevronRight size={14} /></a></section>
            </div>
          </div>

          <div className="bottom-grid">
            <section className="surface-card table-card"><div className="section-card-header"><div><h2>NTL Siap Diperiksa</h2><p>Daftar NTL yang perlu ditindaklanjuti petugas.</p></div><label className="table-search"><Search size={15} /><span className="sr-only">Cari NTL</span><input value={tableQuery} onChange={(e) => { setTableQuery(e.target.value); setPage(1); }} placeholder="Cari NTL" /></label></div><div className="table-wrap"><table><thead><tr><th>Nomor NTL</th><th>Pelanggan</th><th>Wilayah</th><th>Tanggal Terbit</th><th>Status</th><th><span className="sr-only">Aksi</span></th></tr></thead><tbody>{visibleRows.length === 0 ? <tr><td colSpan={6} className="table-empty">Tidak ada NTL yang sesuai. Ubah kata pencarian.</td></tr> : visibleRows.map((row) => <tr key={row.ntl}><td><button className="table-link" onClick={() => selectNtl(row.ntl)}>{row.ntl}</button></td><td>{row.customer}</td><td>{row.region}</td><td>{row.date}</td><td><StatusBadge label={row.status} tone={row.tone as 'info' | 'warning'} /></td><td><button className="table-action" aria-label={`Pilih ${row.ntl}`} onClick={() => { selectNtl(row.ntl); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>Pilih <ChevronRight size={14} /></button></td></tr>)}</tbody></table></div><div className="table-footer"><span>Menampilkan {filteredRows.length ? (page - 1) * 4 + 1 : 0}–{Math.min(page * 4, filteredRows.length)} dari {filteredRows.length} NTL</span><div className="pagination"><button aria-label="Halaman sebelumnya" disabled={page === 1} onClick={() => setPage(Math.max(1, page - 1))}><ChevronLeft size={15} /></button><button className="page-current" aria-current="page">{page}</button><button aria-label="Halaman berikutnya" disabled={page >= totalPages} onClick={() => setPage(Math.min(totalPages, page + 1))}><ChevronRight size={15} /></button></div></div></section>
            <section className="surface-card summary-card"><div className="section-card-header"><div><h2>Ringkasan Upload</h2><p>Bulan ini · {totalUpload} dokumen</p></div><button className="button button-ghost button-small">Bulan ini <ChevronDown size={14} /></button></div><div className="summary-content"><div className="donut-chart" style={{ background: summaryGradient }}><div className="donut-hole"><strong>{totalUpload}</strong><span>Total</span></div></div><div className="summary-legend"><SummaryLegend label="Berhasil" count={summary.success} percentage="88%" tone="success" /><SummaryLegend label="Diproses" count={summary.processing} percentage="8%" tone="warning" /><SummaryLegend label="Gagal" count={summary.failed} percentage="4%" tone="danger" /></div></div><div className="summary-footnote"><AlertCircle size={14} /> Persentase dihitung dari total dokumen bulan ini.</div></section>
          </div>
        </main>
      </div>
    </div>
  );
};

const CardHeading = ({ number, icon: Icon, title, description, compact }: { number?: string; icon: IconType; title: string; description?: string; compact?: boolean }) => <div className={`card-heading ${compact ? 'compact-heading' : ''}`}><div className="heading-icon tone-blue">{number ? <span>{number}</span> : <Icon size={17} />}</div><div><h2>{title}</h2>{description && <p>{description}</p>}</div></div>;
const FieldError = ({ message }: { message: string }) => <span className="field-error" role="alert"><AlertCircle size={13} /> {message}</span>;
const SummaryLegend = ({ label, count, percentage, tone }: { label: string; count: number; percentage: string; tone: 'success' | 'warning' | 'danger' }) => <div className="summary-legend-row"><span className={`legend-dot legend-${tone}`} /><span>{label}</span><strong>{count}</strong><small>{percentage}</small></div>;
