import React, { useEffect, useState } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { ArrowLeft, Download, FileSpreadsheet, Inbox, Trash2 } from 'lucide-react';
import { AuthGate } from '../components/AuthGate';
import { PLNLogo } from '../components/PLNLogo';
import { ArchivedDocument, getArchivedDocuments, removeArchivedDocument } from '../services/archive';

const formatSize = (bytes: number) => bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;

export default function Arsip() {
  const [documents, setDocuments] = useState<ArchivedDocument[]>([]);
  useEffect(() => setDocuments(getArchivedDocuments().sort((a, b) => b.uploadedAt.localeCompare(a.uploadedAt))), []);
  const remove = (id: string) => { removeArchivedDocument(id); setDocuments((current) => current.filter((item) => item.id !== id)); };

  return <AuthGate><div className="archive-page"><Head><title>Arsip &amp; Dokumen | PLN UID Jawa Barat</title></Head>
    <header className="archive-header"><div><Link href="/" className="analytics-back"><ArrowLeft size={16} /> Kembali ke Upload Data</Link><h1>Arsip &amp; Dokumen</h1><p>Kumpulan dokumen Excel yang pernah diunggah. ID yang sama selalu memakai versi terbaru.</p></div><PLNLogo composition="sekunder" size="sm" subtext="UID JAWA BARAT" /></header>
    <main className="archive-content"><div className="archive-toolbar"><div className="archive-count"><Inbox size={18} /><strong>{documents.length}</strong><span>dokumen tersimpan</span></div><Link href="/" className="button button-primary">Upload dokumen baru</Link></div>
      {documents.length === 0 ? <section className="archive-empty"><FileSpreadsheet size={34} /><h2>Belum ada dokumen Excel</h2><p>File XLSX yang diunggah melalui halaman Upload Data akan muncul di sini.</p><Link href="/" className="button button-secondary">Mulai upload</Link></section> : <section className="archive-list">{documents.map((document) => <article className="archive-row" key={document.id}><div className="archive-file-icon"><FileSpreadsheet size={20} /></div><div className="archive-file-copy"><strong>{document.fileName}</strong><span>ID NTL: {document.id} · {formatSize(document.size)}</span><small>{document.customer || 'Pelanggan belum diisi'} · {document.region || 'Wilayah belum diisi'} · {new Date(document.uploadedAt).toLocaleString('id-ID')}</small></div><div className="archive-actions">{document.dataUrl ? <a className="icon-button" href={document.dataUrl} download={document.fileName} aria-label={`Unduh ${document.fileName}`}><Download size={17} /></a> : <span className="archive-unavailable">Metadata tersimpan</span>}<button className="icon-button danger-icon" onClick={() => remove(document.id)} aria-label={`Hapus ${document.fileName}`}><Trash2 size={17} /></button></div></article>)}</section>}
    </main>
  </div></AuthGate>;
}
