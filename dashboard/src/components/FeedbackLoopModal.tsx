import React, { useState } from 'react';
import { submitP2TLFeedback } from '../services/api';
import { PLNLogo } from './PLNLogo';
import { X, AlertTriangle, ShieldCheck, Send } from 'lucide-react';

interface FeedbackModalProps {
  idpel: string;
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const FeedbackLoopModal: React.FC<FeedbackModalProps> = ({
  idpel,
  isOpen,
  onClose,
  onSuccess
}) => {
  const [finding, setFinding] = useState<number>(1);
  const [inspectorId, setInspectorId] = useState('REGU_BDG_01');
  const [baNo, setBaNo] = useState(`BA/P2TL/${new Date().getFullYear()}/${String(Math.floor(Math.random() * 900) + 100)}`);
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      await submitP2TLFeedback({
        idpel_hashed: idpel,
        actual_finding: finding,
        inspector_id: inspectorId,
        berita_acara_no: baNo,
        notes: notes
      });
      onSuccess();
      onClose();
    } catch (err: any) {
      setError(err.message || "Gagal mengirim data feedback.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-brand-navy/60 backdrop-blur-sm p-4">
      <div className="bg-white rounded-lg shadow-float border border-slate-200 w-full max-w-lg overflow-hidden animate-in fade-in zoom-in duration-200">
        {/* Header PLN Corporate Dark Cyan */}
        <div className="bg-brand-navy px-6 py-4 flex items-center justify-between text-white border-b-2 border-brand-yellow">
          <div className="flex items-center gap-3">
            <PLNLogo composition="mark-only" size={28} />
            <div>
              <h3 className="text-sm font-bold tracking-tight">Form Umpan Balik Lapangan P2TL</h3>
              <p className="text-[11px] text-slate-300">Ground Truth Feedback Loop Sistem MLOps PLN</p>
            </div>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white transition">
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4 text-xs text-brand-navy">
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded text-red-700 font-medium">
              {error}
            </div>
          )}

          <div>
            <label className="block font-bold mb-1 text-brand-gray uppercase text-[10px] tracking-wider">
              ID Pelanggan (Target Operasi)
            </label>
            <input
              type="text"
              value={idpel}
              disabled
              className="w-full px-3 py-2 bg-brand-mist border border-slate-200 rounded font-mono text-xs text-brand-navy font-semibold"
            />
          </div>

          <div>
            <label className="block font-bold mb-2 text-brand-navy">Hasil Verifikasi Lapangan Aktual</label>
            <div className="grid grid-cols-2 gap-3">
              <label
                className={`p-3 border rounded flex items-center gap-3 cursor-pointer transition ${
                  finding === 1
                    ? 'border-red-500 bg-red-50/70 text-red-800 font-bold'
                    : 'border-slate-200 hover:bg-slate-50 text-brand-gray'
                }`}
              >
                <input
                  type="radio"
                  name="finding"
                  checked={finding === 1}
                  onChange={() => setFinding(1)}
                  className="accent-red-600"
                />
                <div>
                  <div className="flex items-center gap-1">
                    <AlertTriangle size={13} className="text-red-600" />
                    <span>Temuan Pelanggaran</span>
                  </div>
                  <div className="text-[10px] font-normal text-brand-gray">Terbukti Anomali / NTL</div>
                </div>
              </label>

              <label
                className={`p-3 border rounded flex items-center gap-3 cursor-pointer transition ${
                  finding === 0
                    ? 'border-brand-green bg-emerald-50/70 text-emerald-800 font-bold'
                    : 'border-slate-200 hover:bg-slate-50 text-brand-gray'
                }`}
              >
                <input
                  type="radio"
                  name="finding"
                  checked={finding === 0}
                  onChange={() => setFinding(0)}
                  className="accent-brand-green"
                />
                <div>
                  <div className="flex items-center gap-1">
                    <ShieldCheck size={13} className="text-brand-green" />
                    <span>Normal / Sah</span>
                  </div>
                  <div className="text-[10px] font-normal text-brand-gray">Alat Ukur & Segel Sesuai</div>
                </div>
              </label>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block font-bold mb-1 text-brand-gray uppercase text-[10px]">ID Regu Petugas</label>
              <input
                type="text"
                value={inspectorId}
                onChange={(e) => setInspectorId(e.target.value)}
                required
                className="w-full px-3 py-2 border border-slate-300 rounded text-xs focus:outline-none focus:border-brand-blue"
              />
            </div>
            <div>
              <label className="block font-bold mb-1 text-brand-gray uppercase text-[10px]">No. Berita Acara (BA)</label>
              <input
                type="text"
                value={baNo}
                onChange={(e) => setBaNo(e.target.value)}
                required
                className="w-full px-3 py-2 border border-slate-300 rounded text-xs focus:outline-none focus:border-brand-blue"
              />
            </div>
          </div>

          <div>
            <label className="block font-bold mb-1 text-brand-gray uppercase text-[10px]">
              Catatan Temuan / Modus Anomali Lapangan
            </label>
            <textarea
              rows={3}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Contoh: Ditemukan kawat bypass pada fasa R kWh meter, segel timah rusak, pemakaian tidak terukur..."
              className="w-full px-3 py-2 border border-slate-300 rounded text-xs focus:outline-none focus:border-brand-blue"
            />
          </div>

          <div className="pt-3 border-t border-slate-200 flex justify-end gap-3">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-brand-navy rounded font-bold transition"
            >
              Batal
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2 bg-brand-blue hover:bg-brand-blue-deep text-white rounded font-bold shadow-sm transition disabled:opacity-50 flex items-center gap-2"
            >
              <Send size={13} />
              {loading ? "Menerbitkan ke Kafka..." : "Kirim Umpan Balik"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
