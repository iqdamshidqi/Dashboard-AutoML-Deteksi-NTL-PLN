import React, { useState } from 'react';
import { PredictionResult } from '../services/api';
import { Search, Filter, FileText, AlertTriangle, ShieldCheck } from 'lucide-react';

interface TargetOperationTableProps {
  customers: PredictionResult[];
  onSelectCustomerForFeedback: (idpel: string) => void;
}

export const TargetOperationTable: React.FC<TargetOperationTableProps> = ({
  customers,
  onSelectCustomerForFeedback
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [filterRisk, setFilterRisk] = useState('ALL');

  const filteredData = customers.filter((c) => {
    const matchesSearch = c.idpel_hashed.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesRisk = filterRisk === 'ALL' || c.risk_level.toUpperCase() === filterRisk.toUpperCase();
    return matchesSearch && matchesRisk;
  });

  const getRiskBadge = (level: string) => {
    switch (level.toUpperCase()) {
      case 'KRITIS':
        return 'bg-red-50 text-red-700 border-red-200';
      case 'TINGGI':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'SEDANG':
        return 'bg-sky-50 text-brand-blue border-sky-200';
      default:
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200 shadow-card overflow-hidden mb-6">
      {/* Header & Controls */}
      <div className="p-5 border-b border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-bold text-brand-navy">Daftar Prioritas Target Operasi (TO) P2TL</h2>
            <span className="px-2.5 py-0.5 rounded text-[10px] font-bold bg-brand-mist text-brand-blue border border-brand-blue/20">
              COST-SENSITIVE OPTIMIZED
            </span>
          </div>
          <p className="text-xs text-brand-gray mt-1">
            Daftar pelanggan terindikasi kecurangan yang diurutkan untuk meminimalkan kerugian finansial PLN UID Jawa Barat.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Search Box */}
          <div className="relative">
            <input
              type="text"
              placeholder="Cari ID Pelanggan (Hash)..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-9 pr-4 py-2 border border-slate-300 rounded text-xs w-64 focus:outline-none focus:border-brand-blue focus:ring-1 focus:ring-brand-blue font-mono"
            />
            <Search size={14} className="absolute left-3 top-2.5 text-brand-gray" />
          </div>

          {/* Filter Risk */}
          <div className="relative flex items-center">
            <select
              value={filterRisk}
              onChange={(e) => setFilterRisk(e.target.value)}
              className="pl-8 pr-4 py-2 border border-slate-300 rounded text-xs bg-white text-brand-navy focus:outline-none focus:border-brand-blue"
            >
              <option value="ALL">Semua Tingkat Risiko</option>
              <option value="KRITIS">Kritis (Prob ≥ 75%)</option>
              <option value="TINGGI">Tinggi (Prob 50-74%)</option>
              <option value="SEDANG">Sedang (Prob 25-49%)</option>
              <option value="RENDAH">Rendah (Prob &lt; 25%)</option>
            </select>
            <Filter size={14} className="absolute left-2.5 top-2.5 text-brand-gray pointer-events-none" />
          </div>
        </div>
      </div>

      {/* Table Data */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-brand-navy">
          <thead className="bg-brand-mist text-brand-navy uppercase font-bold text-[11px] tracking-wider border-b border-slate-200">
            <tr>
              <th className="px-5 py-3.5">No</th>
              <th className="px-5 py-3.5">ID Pelanggan (Hashed)</th>
              <th className="px-5 py-3.5">Skor Probabilitas NTL</th>
              <th className="px-5 py-3.5">Tingkat Risiko</th>
              <th className="px-5 py-3.5">Estimasi Kelas</th>
              <th className="px-5 py-3.5">Expected Cost</th>
              <th className="px-5 py-3.5 text-center">Aksi Verifikasi</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 font-medium">
            {filteredData.length === 0 ? (
              <tr>
                <td colSpan={7} className="px-5 py-8 text-center text-brand-gray">
                  Tidak ada data pelanggan yang sesuai dengan filter pencarian.
                </td>
              </tr>
            ) : (
              filteredData.map((row, idx) => (
                <tr key={row.idpel_hashed} className="hover:bg-slate-50 transition">
                  <td className="px-5 py-3 text-brand-gray">{idx + 1}</td>
                  <td className="px-5 py-3 font-mono text-brand-navy font-semibold truncate max-w-[200px]" title={row.idpel_hashed}>
                    {row.idpel_hashed.substring(0, 16)}...
                  </td>
                  <td className="px-5 py-3">
                    <div className="flex items-center gap-2">
                      <div className="w-20 bg-slate-200 rounded-full h-2 overflow-hidden">
                        <div
                          className={`h-full ${
                            row.probability_score >= 0.75
                              ? 'bg-red-500'
                              : row.probability_score >= 0.50
                              ? 'bg-brand-yellow'
                              : 'bg-brand-green'
                          }`}
                          style={{ width: `${Math.min(100, row.probability_score * 100)}%` }}
                        />
                      </div>
                      <span className="font-bold text-brand-navy">
                        {(row.probability_score * 100).toFixed(1)}%
                      </span>
                    </div>
                  </td>
                  <td className="px-5 py-3">
                    <span className={`px-2.5 py-1 rounded text-[11px] font-bold border ${getRiskBadge(row.risk_level)}`}>
                      {row.risk_level}
                    </span>
                  </td>
                  <td className="px-5 py-3">
                    <span className={row.predicted_class === 1 ? "text-red-600 font-bold flex items-center gap-1" : "text-brand-gray flex items-center gap-1"}>
                      {row.predicted_class === 1 ? <AlertTriangle size={13} /> : <ShieldCheck size={13} />}
                      {row.prediction_label}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-brand-navy font-medium">
                    Rp {(row.expected_cost * 150000).toLocaleString('id-ID')}
                  </td>
                  <td className="px-5 py-3 text-center">
                    <button
                      onClick={() => onSelectCustomerForFeedback(row.idpel_hashed)}
                      className="px-3.5 py-1.5 bg-brand-blue hover:bg-brand-blue-deep text-white rounded text-xs font-bold shadow-sm transition inline-flex items-center gap-1.5"
                    >
                      <FileText size={13} />
                      Input BA P2TL
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
