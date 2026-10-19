import React, { useState } from 'react';
import { DriftMetrics, triggerModelReload } from '../services/api';
import { RefreshCw, CheckCircle2, AlertOctagon, Activity } from 'lucide-react';

interface DriftMonitoringProps {
  driftData: DriftMetrics;
  onRefresh: () => void;
}

export const DriftMonitoringChart: React.FC<DriftMonitoringProps> = ({ driftData, onRefresh }) => {
  const [reloading, setReloading] = useState(false);
  const [reloadMessage, setReloadMessage] = useState<string | null>(null);

  const handleHotSwap = async () => {
    setReloading(true);
    setReloadMessage(null);
    try {
      const res = await triggerModelReload();
      setReloadMessage(`Hot-swap Sukses! Versi model aktif: ${res.active_version}`);
      onRefresh();
    } catch (e: any) {
      setReloadMessage(`Gagal Hot-swap: ${e.message}`);
    } finally {
      setReloading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6 mb-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-bold text-brand-navy">Pemantauan Data Drift & Concept Drift (MLOps)</h2>
            <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
              {driftData.status}
            </span>
          </div>
          <p className="text-xs text-brand-gray mt-0.5">
            Pemeriksaan otomatis via Uji Dua Sampel Kolmogorov-Smirnov (KS-Test) & Population Stability Index (PSI).
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleHotSwap}
            disabled={reloading}
            className="px-4 py-2 bg-brand-blue hover:bg-brand-blue-deep text-white rounded text-xs font-bold shadow-sm transition disabled:opacity-50 flex items-center gap-2"
          >
            <RefreshCw size={14} className={reloading ? "animate-spin" : ""} />
            {reloading ? "Memuat Ulang Model..." : "Trigger Hot-Swapping Model"}
          </button>
        </div>
      </div>

      {reloadMessage && (
        <div className="mt-3 p-3 bg-sky-50 border border-sky-200 rounded text-xs text-brand-navy font-medium">
          {reloadMessage}
        </div>
      )}

      {/* Grid Status Drift Fitur */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-5">
        {Object.entries(driftData.features).map(([feat, stats]) => (
          <div key={feat} className="bg-brand-mist border border-slate-200 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs font-bold text-brand-navy">{feat}</span>
              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-700">
                {stats.status}
              </span>
            </div>

            <div className="mt-3 space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-brand-gray">KS-Test Statistic:</span>
                <span className="font-semibold text-brand-navy">{stats.ks_statistic.toFixed(4)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-brand-gray">KS p-value (Batas &gt; 0.05):</span>
                <span className={`font-semibold ${stats.p_value < 0.05 ? 'text-red-600' : 'text-emerald-600'}`}>
                  {stats.p_value.toFixed(3)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-brand-gray">PSI (Batas &lt; 0.25):</span>
                <span className={`font-semibold ${stats.psi >= 0.25 ? 'text-red-600' : 'text-brand-navy'}`}>
                  {stats.psi.toFixed(4)}
                </span>
              </div>
            </div>

            {/* Visual Mini Progress Bar PSI */}
            <div className="mt-3">
              <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                <div
                  className={`h-full ${stats.psi >= 0.25 ? 'bg-red-500' : stats.psi >= 0.10 ? 'bg-brand-yellow' : 'bg-brand-green'}`}
                  style={{ width: `${Math.min(100, (stats.psi / 0.3) * 100)}%` }}
                />
              </div>
              <div className="flex justify-between text-[9px] text-brand-gray mt-1 font-medium">
                <span>Stabil (&lt;0.10)</span>
                <span>Moderat (0.10-0.25)</span>
                <span>Drift (&gt;0.25)</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Real Concept Drift Card */}
      <div className="mt-5 p-4 bg-brand-mist border border-brand-blue/20 rounded-lg flex flex-col md:flex-row items-center justify-between gap-4">
        <div>
          <h4 className="text-xs font-bold text-brand-navy">Uji Real Concept Drift (vs Label Umpan Balik P2TL)</h4>
          <p className="text-[11px] text-brand-gray mt-0.5">
            Mengevaluasi penurunan F1-Score DAN Recall terhadap data inspeksi lapangan (Ambang batas drop &ge; 10%).
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-4 text-xs">
          <div>
            <span className="text-brand-gray text-[10px] block">F1 (Base &rarr; Curr)</span>
            <span className="font-bold text-brand-navy">
              {driftData.concept_drift.baseline_f1.toFixed(3)} &rarr; {driftData.concept_drift.current_f1.toFixed(3)}
            </span>
            <span className="text-[10px] text-slate-500 block">&Delta; F1: {driftData.concept_drift.f1_drop.toFixed(3)}</span>
          </div>
          {driftData.concept_drift.baseline_recall !== undefined && driftData.concept_drift.current_recall !== undefined && (
            <div>
              <span className="text-brand-gray text-[10px] block">Recall (Base &rarr; Curr)</span>
              <span className="font-bold text-brand-blue">
                {driftData.concept_drift.baseline_recall.toFixed(3)} &rarr; {driftData.concept_drift.current_recall.toFixed(3)}
              </span>
              <span className="text-[10px] text-slate-500 block">&Delta; Recall: {(driftData.concept_drift.recall_drop || 0).toFixed(3)}</span>
            </div>
          )}
          <span className={`px-2.5 py-1 rounded text-[11px] font-bold ${
            driftData.concept_drift.is_drift ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
          }`}>
            {driftData.concept_drift.is_drift ? "Drift Terdeteksi (Trigger Retrain)" : "Model Presisi & Stabil"}
          </span>
        </div>
      </div>
    </div>
  );
};
