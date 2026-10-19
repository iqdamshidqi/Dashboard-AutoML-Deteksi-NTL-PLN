import React, { useState } from 'react';
import { MapPin, Zap, AlertCircle, Download } from 'lucide-react';

interface DistrictCluster {
  id: string;
  name: string;
  up3: string;
  lat: number;
  lng: number;
  anomalyRate: number;
  totalCustomers: number;
  unbalanceGardus: number;
  riskStatus: 'KRITIS' | 'TINGGI' | 'SEDANG' | 'NORMAL';
}

const WEST_JAVA_DISTRICTS: DistrictCluster[] = [
  { id: '1', name: 'Kota Bandung', up3: 'UP3 Bandung', lat: -6.9175, lng: 107.6191, anomalyRate: 24.5, totalCustomers: 125000, unbalanceGardus: 34, riskStatus: 'KRITIS' },
  { id: '2', name: 'Kab. Karawang', up3: 'UP3 Karawang', lat: -6.3074, lng: 107.3056, anomalyRate: 21.2, totalCustomers: 98000, unbalanceGardus: 28, riskStatus: 'KRITIS' },
  { id: '3', name: 'Kota Bekasi', up3: 'UP3 Bekasi', lat: -6.2383, lng: 106.9756, anomalyRate: 19.8, totalCustomers: 142000, unbalanceGardus: 42, riskStatus: 'TINGGI' },
  { id: '4', name: 'Kab. Bogor', up3: 'UP3 Bogor', lat: -6.5971, lng: 106.8060, anomalyRate: 17.6, totalCustomers: 165000, unbalanceGardus: 31, riskStatus: 'TINGGI' },
  { id: '5', name: 'Kota Cirebon', up3: 'UP3 Cirebon', lat: -6.7320, lng: 108.5523, anomalyRate: 16.4, totalCustomers: 76000, unbalanceGardus: 19, riskStatus: 'TINGGI' },
  { id: '6', name: 'Kab. Garut', up3: 'UP3 Garut', lat: -7.2278, lng: 107.9087, anomalyRate: 11.8, totalCustomers: 85000, unbalanceGardus: 14, riskStatus: 'SEDANG' },
  { id: '7', name: 'Kota Tasikmalaya', up3: 'UP3 Tasikmalaya', lat: -7.3274, lng: 108.2207, anomalyRate: 9.5, totalCustomers: 64000, unbalanceGardus: 9, riskStatus: 'SEDANG' },
  { id: '8', name: 'Kab. Sukabumi', up3: 'UP3 Sukabumi', lat: -6.9277, lng: 106.9299, anomalyRate: 7.2, totalCustomers: 92000, unbalanceGardus: 8, riskStatus: 'NORMAL' }
];

export const GeospatialMap: React.FC = () => {
  const [selectedDistrict, setSelectedDistrict] = useState<DistrictCluster | null>(WEST_JAVA_DISTRICTS[0]);

  const getRiskColor = (status: string) => {
    switch (status) {
      case 'KRITIS': return 'bg-red-50 text-red-600 border-red-200';
      case 'TINGGI': return 'bg-amber-50 text-amber-600 border-amber-200';
      case 'SEDANG': return 'bg-sky-50 text-brand-blue border-sky-200';
      default: return 'bg-emerald-50 text-brand-green border-emerald-200';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6 mb-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-5">
        <div>
          <h2 className="text-lg font-bold text-brand-navy">Sebaran Geospasial Konsentrasi NTL & Gardu Unbalance</h2>
          <p className="text-xs text-brand-gray mt-0.5">
            Pemetaan klaster wilayah kerja PLN UID Jawa Barat berdasarkan rasio anomali pemakaian energi dan beban trafo.
          </p>
        </div>
        <div className="flex items-center gap-3 text-xs font-semibold text-brand-navy">
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-red-500 inline-block"/> Kritis</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-brand-yellow inline-block"/> Tinggi</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-brand-blue inline-block"/> Sedang</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-brand-green inline-block"/> Normal</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Peta Interaktif UI (Deep Current Navy Canvas) */}
        <div className="lg:col-span-2 relative bg-brand-navy rounded-lg overflow-hidden h-[380px] border border-slate-800 flex flex-col items-center justify-center p-6">
          <div className="absolute inset-0 opacity-15 bg-[radial-gradient(#139CBD_1px,transparent_1px)] [background-size:20px_20px]" />
          
          <div className="relative z-10 w-full h-full flex flex-wrap items-center justify-around content-center gap-4">
            {WEST_JAVA_DISTRICTS.map((district) => (
              <button
                key={district.id}
                onClick={() => setSelectedDistrict(district)}
                className={`relative group p-3.5 rounded border backdrop-blur-md transition-all ${
                  selectedDistrict?.id === district.id
                    ? 'bg-brand-blue/30 border-brand-yellow scale-105 shadow-float'
                    : 'bg-slate-800/70 border-slate-700 hover:border-brand-blue'
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className={`w-3 h-3 rounded-full animate-pulse ${
                    district.riskStatus === 'KRITIS' ? 'bg-red-500' :
                    district.riskStatus === 'TINGGI' ? 'bg-brand-yellow' :
                    district.riskStatus === 'SEDANG' ? 'bg-brand-blue' : 'bg-brand-green'
                  }`} />
                  <span className="text-xs font-bold text-white">{district.name}</span>
                </div>
                <div className="text-[10px] text-slate-300 mt-1">
                  Anomali NTL: <span className="font-bold text-brand-yellow">{district.anomalyRate}%</span>
                </div>
              </button>
            ))}
          </div>

          <div className="absolute bottom-3 right-3 bg-brand-navy/90 backdrop-blur-sm border border-slate-700 px-3 py-1.5 rounded text-[10px] text-slate-300">
            Sistem Geospasial PLN UID Jawa Barat • 107.6191° E, 6.9175° S
          </div>
        </div>

        {/* Panel Detail Klaster Wilayah Terpilih */}
        <div className="bg-brand-mist rounded-lg p-5 border border-slate-200 flex flex-col justify-between">
          {selectedDistrict ? (
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-slate-200">
                <div>
                  <h3 className="text-base font-bold text-brand-navy">{selectedDistrict.name}</h3>
                  <p className="text-xs text-brand-gray">{selectedDistrict.up3}</p>
                </div>
                <span className={`px-2.5 py-1 rounded text-xs font-bold border ${getRiskColor(selectedDistrict.riskStatus)}`}>
                  {selectedDistrict.riskStatus}
                </span>
              </div>

              <div className="space-y-3 mt-4 text-xs">
                <div className="flex justify-between py-1.5 border-b border-slate-200/80">
                  <span className="text-brand-gray">Transformer Fraud Rate:</span>
                  <span className="font-bold text-brand-navy">{selectedDistrict.anomalyRate}%</span>
                </div>
                <div className="flex justify-between py-1.5 border-b border-slate-200/80">
                  <span className="text-brand-gray">Gardu Unbalance:</span>
                  <span className="font-bold text-red-600">{selectedDistrict.unbalanceGardus} Gardu</span>
                </div>
                <div className="flex justify-between py-1.5 border-b border-slate-200/80">
                  <span className="text-brand-gray">Total Pelanggan Terpasang:</span>
                  <span className="font-bold text-brand-navy">{selectedDistrict.totalCustomers.toLocaleString('id-ID')}</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-brand-gray">Alokasi Tim P2TL:</span>
                  <span className="font-bold text-brand-blue">Regu Lapangan TM / TR</span>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-xs text-brand-gray">Pilih titik wilayah pada peta untuk melihat profil teknis.</p>
          )}

          <div className="mt-4 pt-3 border-t border-slate-200">
            <button className="w-full py-2.5 bg-brand-navy hover:bg-slate-800 text-white rounded text-xs font-bold shadow-sm transition flex items-center justify-center gap-2">
              <Download size={14} />
              Ekspor Target Operasi Wilayah Ini
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
