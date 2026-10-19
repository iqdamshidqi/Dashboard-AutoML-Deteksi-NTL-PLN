import React, { useState, useEffect } from 'react';
import { EDASummary, fetchEDASummary } from '../services/api';
import { PieChart, TrendingUp, AlertTriangle, Layers, Calendar, BarChart2 } from 'lucide-react';

export const EDAAnalyticsView: React.FC = () => {
  const [edaData, setEdaData] = useState<EDASummary | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      const data = await fetchEDASummary();
      setEdaData(data);
      setLoading(false);
    };
    load();
  }, []);

  if (loading || !edaData) {
    return (
      <div className="bg-white rounded-lg border border-slate-200 p-8 text-center text-brand-gray text-xs">
        Memuat data Exploratory Data Analysis (EDA)...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Info */}
      <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-brand-navy">Eksplorasi Data Analitik (EDA) Big Data P2TL</h2>
              <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-sky-100 text-sky-800 border border-sky-300">
                4.774.340 Observasi
              </span>
            </div>
            <p className="text-xs text-brand-gray mt-1">
              Analisis profil beban, ketidakseimbangan kelas target, deteksi pencilan (outliers), dan analisis bivariat kecurangan NTL.
            </p>
          </div>
          <div className="text-right text-xs">
            <span className="text-brand-gray block text-[10px]">Dataset Sumber</span>
            <span className="font-mono font-bold text-brand-navy">dataset-automl-final-170525.csv</span>
          </div>
        </div>

        {/* 1. Ketidakseimbangan Kelas (Class Imbalance) */}
        <div className="mt-5">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <PieChart size={16} className="text-brand-blue" />
              <h3 className="text-xs font-bold text-brand-navy uppercase tracking-wider">
                Distribusi Variabel Respon (HASIL_PERIKSA)
              </h3>
            </div>
            <span className="text-xs font-bold text-red-600">
              Rasio Ketimpangan {edaData.class_imbalance.imbalance_ratio}
            </span>
          </div>

          <div className="w-full bg-slate-100 rounded-lg overflow-hidden flex h-6 border border-slate-200">
            <div
              style={{ width: `${edaData.class_imbalance.percentages[0]}%` }}
              className="bg-emerald-600 text-white flex items-center justify-center text-[10px] font-bold px-2"
              title={`Normal: ${edaData.class_imbalance.counts[0].toLocaleString()} baris (93.0%)`}
            >
              Normal (93.0%)
            </div>
            <div
              style={{ width: `${edaData.class_imbalance.percentages[1]}%` }}
              className="bg-red-600 text-white flex items-center justify-center text-[10px] font-bold px-2 whitespace-nowrap"
              title={`Temuan: ${edaData.class_imbalance.counts[1].toLocaleString()} baris (7.0%)`}
            >
              Temuan (7.0%)
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3 text-xs">
            <div className="p-3 bg-emerald-50 rounded border border-emerald-200 flex justify-between items-center">
              <div>
                <span className="text-emerald-800 font-bold block">Kelas 0 (Normal / Sah)</span>
                <span className="text-[11px] text-emerald-700">Pelanggan tanpa indikasi penyimpangan</span>
              </div>
              <span className="text-base font-extrabold text-emerald-900 font-mono">
                {edaData.class_imbalance.counts[0].toLocaleString()} ({edaData.class_imbalance.percentages[0]}%)
              </span>
            </div>
            <div className="p-3 bg-red-50 rounded border border-red-200 flex justify-between items-center">
              <div>
                <span className="text-red-800 font-bold block">Kelas 1 (Temuan NTL / Anomali)</span>
                <span className="text-[11px] text-red-700">Pelanggan terbukti melakukan pelanggaran energi</span>
              </div>
              <span className="text-base font-extrabold text-red-900 font-mono">
                {edaData.class_imbalance.counts[1].toLocaleString()} ({edaData.class_imbalance.percentages[1]}%)
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Grid: Korelasi Fitur & Profil Beban Temporal */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Korelasi Fitur terhadap Target */}
        <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
          <div className="flex items-center gap-2 mb-4 pb-3 border-b border-slate-200">
            <BarChart2 size={16} className="text-brand-blue" />
            <h3 className="text-xs font-bold text-brand-navy uppercase tracking-wider">
              Korelasi Fitur Prediktor terhadap Target (Pearson r)
            </h3>
          </div>
          <div className="space-y-3">
            {edaData.feature_correlations.features.map((feat, idx) => {
              const corr = edaData.feature_correlations.target_correlation[idx];
              const pct = Math.round(corr * 100);
              return (
                <div key={feat} className="text-xs">
                  <div className="flex justify-between font-mono font-medium text-slate-700 mb-1">
                    <span className="uppercase">{feat}</span>
                    <span className="font-bold text-brand-navy">{corr.toFixed(3)}</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
                    <div
                      className="bg-brand-blue h-full rounded-full transition-all duration-500"
                      style={{ width: `${pct * 2}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Profil Beban Temporal Bulanan */}
        <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
          <div className="flex items-center gap-2 mb-4 pb-3 border-b border-slate-200">
            <Calendar size={16} className="text-brand-yellow" />
            <h3 className="text-xs font-bold text-brand-navy uppercase tracking-wider">
              Profil Beban Rata-rata & Rasio Anomali Bulanan
            </h3>
          </div>
          <div className="space-y-2">
            <div className="grid grid-cols-12 gap-1 text-center font-mono text-[10px] text-brand-gray font-semibold mb-2">
              {edaData.temporal_profile.months.map((m) => (
                <span key={m}>{m}</span>
              ))}
            </div>

            {/* Visualisasi Bar Anomaly Rate */}
            <div className="grid grid-cols-12 gap-1 h-28 items-end bg-slate-50 p-2 rounded border border-slate-100">
              {edaData.temporal_profile.anomaly_rate_pct.map((rate, idx) => (
                <div key={idx} className="flex flex-col items-center h-full justify-end group relative">
                  <div
                    className={`w-full rounded-t transition-all ${rate >= 7.5 ? 'bg-red-500' : 'bg-brand-blue'}`}
                    style={{ height: `${(rate / 10) * 100}%` }}
                  />
                  <span className="text-[9px] font-bold text-slate-700 mt-1">{rate}%</span>
                  <div className="hidden group-hover:block absolute bottom-12 bg-slate-900 text-white text-[10px] p-1.5 rounded shadow z-20 whitespace-nowrap">
                    Beban: {edaData.temporal_profile.avg_load_kwh[idx]} kWh | Anomali: {rate}%
                  </div>
                </div>
              ))}
            </div>
            <p className="text-[10px] text-brand-gray mt-2 text-center">
              Puncak anomali kecurangan terjadi pada bulan Juli-Agustus (musim kemarau/beban puncak AC).
            </p>
          </div>
        </div>
      </div>

      {/* Bivariate Fraud Analysis Highlights */}
      <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
        <div className="flex items-center gap-2 mb-4 pb-3 border-b border-slate-200">
          <AlertTriangle size={16} className="text-red-500" />
          <h3 className="text-xs font-bold text-brand-navy uppercase tracking-wider">
            Temuan Utama Analisis Bivariat (Rasio Pelanggaran Tertinggi per Kategori)
          </h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          {/* Tarif */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block">Kategori Tarif</span>
            <div className="mt-2 space-y-1.5">
              <div className="flex justify-between items-center">
                <span>Pemerintah</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-red-100 text-red-800">59,51%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Sosial</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-orange-100 text-orange-800">34,15%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Bisnis</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-yellow-100 text-yellow-800">12,28%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Rumah Tangga</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-slate-200 text-slate-800">5,48%</span>
              </div>
            </div>
          </div>

          {/* Jenis Layanan */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block">Jenis Layanan</span>
            <div className="mt-2 space-y-2">
              <div className="p-2 rounded bg-white border border-slate-200">
                <div className="flex justify-between text-xs font-semibold">
                  <span>PASKABAYAR</span>
                  <span className="text-red-600 font-bold">16,92%</span>
                </div>
                <p className="text-[10px] text-slate-500 mt-0.5">264.065 kasus temuan dari 1,56 juta pelanggan</p>
              </div>
              <div className="p-2 rounded bg-white border border-slate-200">
                <div className="flex justify-between text-xs font-semibold">
                  <span>PRABAYAR</span>
                  <span className="text-emerald-600 font-bold">2,19%</span>
                </div>
                <p className="text-[10px] text-slate-500 mt-0.5">70.377 kasus temuan dari 3,21 juta pelanggan</p>
              </div>
            </div>
          </div>

          {/* Kondisi Wilayah */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block">Kondisi Wilayah</span>
            <div className="mt-2 space-y-1.5">
              <div className="flex justify-between items-center">
                <span>Pantai Selatan</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-red-100 text-red-800">13,99%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Pantai Utara</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-slate-200 text-slate-800">5,28%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Dataran Rendah</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-slate-200 text-slate-800">4,89%</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Dataran Tinggi</span>
                <span className="px-2 py-0.5 rounded font-mono font-bold bg-emerald-100 text-emerald-800">4,64%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
