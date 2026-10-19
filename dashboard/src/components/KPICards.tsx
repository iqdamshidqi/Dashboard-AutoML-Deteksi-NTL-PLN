import React from 'react';
import { KPIMetrics } from '../services/api';
import { Zap, CheckCircle2, TrendingUp, DollarSign, Activity } from 'lucide-react';

interface KPICardsProps {
  metrics: KPIMetrics;
}

export const KPICards: React.FC<KPICardsProps> = ({ metrics }) => {
  const formatRupiah = (val: number) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      maximumFractionDigits: 0
    }).format(val);
  };

  const formatNumber = (val: number) => {
    return new Intl.NumberFormat('id-ID').format(val);
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 my-6">
      {/* 1. Pelanggan Terperiksa */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-card hover:shadow-float transition-all relative overflow-hidden group">
        <div className="flex items-center justify-between">
          <p className="text-[11px] font-bold uppercase tracking-wider text-brand-gray">Pelanggan Terperiksa</p>
          <div className="w-8 h-8 rounded bg-brand-mist flex items-center justify-center text-brand-blue">
            <Activity size={18} />
          </div>
        </div>
        <div className="mt-3">
          <h3 className="text-2xl font-bold text-brand-navy">{formatNumber(metrics.total_inspections)}</h3>
          <p className="text-xs text-brand-gray mt-1 flex items-center gap-1">
            Temuan NTL: <span className="font-bold text-red-600">{formatNumber(metrics.total_findings)}</span>
          </p>
        </div>
        <div className="w-12 h-1 bg-brand-blue mt-3 rounded-full" />
      </div>

      {/* 2. Hit Rate Kumulatif */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-card hover:shadow-float transition-all relative overflow-hidden group">
        <div className="flex items-center justify-between">
          <p className="text-[11px] font-bold uppercase tracking-wider text-brand-gray">Hit Rate Kumulatif</p>
          <div className="w-8 h-8 rounded bg-emerald-50 flex items-center justify-center text-emerald-600">
            <CheckCircle2 size={18} />
          </div>
        </div>
        <div className="mt-3">
          <h3 className="text-2xl font-bold text-brand-navy">{(metrics.hit_rate * 100).toFixed(1)}%</h3>
          <p className="text-xs text-brand-gray mt-1">
            Target Presisi P2TL Lapangan
          </p>
        </div>
        <div className="w-12 h-1 bg-brand-green mt-3 rounded-full" />
      </div>

      {/* 3. Fold Improvement */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-card hover:shadow-float transition-all relative overflow-hidden group">
        <div className="flex items-center justify-between">
          <p className="text-[11px] font-bold uppercase tracking-wider text-brand-gray">Fold Improvement</p>
          <div className="w-8 h-8 rounded bg-amber-50 flex items-center justify-center text-brand-navy">
            <TrendingUp size={18} />
          </div>
        </div>
        <div className="mt-3">
          <h3 className="text-2xl font-bold text-brand-blue">{metrics.fold_improvement.toFixed(2)}x</h3>
          <p className="text-xs text-brand-gray mt-1">
            Efisiensi Penargetan TO
          </p>
        </div>
        <div className="w-12 h-1 bg-brand-yellow mt-3 rounded-full" />
      </div>

      {/* 4. Penyelamatan Energi kWh */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-card hover:shadow-float transition-all relative overflow-hidden group">
        <div className="flex items-center justify-between">
          <p className="text-[11px] font-bold uppercase tracking-wider text-brand-gray">Penyelamatan Energi</p>
          <div className="w-8 h-8 rounded bg-sky-50 flex items-center justify-center text-brand-blue">
            <Zap size={18} />
          </div>
        </div>
        <div className="mt-3">
          <h3 className="text-2xl font-bold text-brand-navy">{formatNumber(metrics.saved_kwh)} <span className="text-sm font-normal text-brand-gray">kWh</span></h3>
          <p className="text-xs text-brand-gray mt-1">
            Akumulasi kWh Terselamatkan
          </p>
        </div>
        <div className="w-12 h-1 bg-brand-blue mt-3 rounded-full" />
      </div>

      {/* 5. Penyelamatan Finansial Rp */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-card hover:shadow-float transition-all relative overflow-hidden group">
        <div className="flex items-center justify-between">
          <p className="text-[11px] font-bold uppercase tracking-wider text-brand-gray">Penyelamatan Rupiah</p>
          <div className="w-8 h-8 rounded bg-purple-50 flex items-center justify-center text-purple-600">
            <DollarSign size={18} />
          </div>
        </div>
        <div className="mt-3">
          <h3 className="text-xl font-bold text-brand-navy truncate" title={formatRupiah(metrics.saved_rupiah)}>
            {formatRupiah(metrics.saved_rupiah)}
          </h3>
          <p className="text-xs text-brand-gray mt-1">
            Tarif Rerata Rp1.444/kWh
          </p>
        </div>
        <div className="w-12 h-1 bg-brand-navy mt-3 rounded-full" />
      </div>
    </div>
  );
};
