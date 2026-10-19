import React, { useEffect, useState } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { ArrowLeft, BarChart3, Map, PieChart, Activity, type LucideIcon } from 'lucide-react';
import { KPICards } from '../components/KPICards';
import { TargetOperationTable } from '../components/TargetOperationTable';
import { GeospatialMap } from '../components/GeospatialMap';
import { DriftMonitoringChart } from '../components/DriftMonitoringChart';
import { FeedbackLoopModal } from '../components/FeedbackLoopModal';
import { EDAAnalyticsView } from '../components/EDAAnalyticsView';
import { DriftMetrics, KPIMetrics, PredictionResult, fetchDriftMetrics, fetchKPIMetrics } from '../services/api';
import { PLNLogo } from '../components/PLNLogo';
import { AuthGate } from '../components/AuthGate';

const examplePredictions: PredictionResult[] = [
  { idpel_hashed: 'dab43eca2dcf5712136e200c6935ca1ceb8d45faf7b3ecbb82ef707989938505', probability_score: 0.942, predicted_class: 1, prediction_label: 'Temuan P2TL', risk_level: 'Kritis', expected_cost: 0.08, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-12T10:24:00+07:00' },
  { idpel_hashed: '61dbe04022aa12048d02c5c2842191afaf41849f16e5063de2c2842aa97ce890', probability_score: 0.887, predicted_class: 1, prediction_label: 'Temuan P2TL', risk_level: 'Kritis', expected_cost: 0.12, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-12T09:17:00+07:00' },
  { idpel_hashed: '72cc8b919a2e3f45812984bbcdfe198273948572839485728394857283948572', probability_score: 0.764, predicted_class: 1, prediction_label: 'Temuan P2TL', risk_level: 'Kritis', expected_cost: 0.24, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-11T16:42:00+07:00' },
  { idpel_hashed: '8394857283948572839485728394857283948572839485728394857283948572', probability_score: 0.631, predicted_class: 1, prediction_label: 'Temuan P2TL', risk_level: 'Tinggi', expected_cost: 0.37, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-11T14:05:00+07:00' },
  { idpel_hashed: 'fae764bd412a80035787df13666c17a8dcb0177be160e14b72e909152667445c', probability_score: 0.385, predicted_class: 0, prediction_label: 'Normal', risk_level: 'Sedang', expected_cost: 3.85, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-10T10:00:00+07:00' },
  { idpel_hashed: '935d2ac242a7c1336f42b5f009bed1ec4113b14b3ea9e8eb6f225af217a0f6c4', probability_score: 0.142, predicted_class: 0, prediction_label: 'Normal', risk_level: 'Rendah', expected_cost: 1.42, model_version: 'v1.2.0-cost-opt', timestamp: '2025-06-09T10:00:00+07:00' }
];

type Tab = 'OPERASIONAL' | 'GIS' | 'MLOPS' | 'EDA';
const tabs: { key: Tab; label: string; icon: LucideIcon }[] = [
  { key: 'OPERASIONAL', label: 'Target Operasi', icon: Activity },
  { key: 'GIS', label: 'Peta Geospasial', icon: Map },
  { key: 'MLOPS', label: 'Pemantauan Drift', icon: BarChart3 },
  { key: 'EDA', label: 'Eksplorasi Data', icon: PieChart }
];

export default function Analitik() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<Tab>('OPERASIONAL');
  const [kpiMetrics, setKpiMetrics] = useState<KPIMetrics | null>(null);
  const [driftMetrics, setDriftMetrics] = useState<DriftMetrics | null>(null);
  const [selectedIdpel, setSelectedIdpel] = useState<string | null>(null);
  const [notice, setNotice] = useState('');

  const loadData = async () => {
    const [kpi, drift] = await Promise.all([fetchKPIMetrics(), fetchDriftMetrics()]);
    setKpiMetrics(kpi);
    setDriftMetrics(drift);
  };
  useEffect(() => { loadData(); }, []);
  useEffect(() => {
    const requestedTab = router.query.tab;
    if (typeof requestedTab === 'string' && tabs.some((tab) => tab.key === requestedTab)) setActiveTab(requestedTab as Tab);
  }, [router.query.tab]);

  return <AuthGate><div className="analytics-page">
    <Head><title>Dashboard Analitik P2TL | PLN UID Jawa Barat</title></Head>
    <header className="analytics-header">
      <div>
        <Link href="/" className="analytics-back"><ArrowLeft size={16} /> Kembali ke Upload Data</Link>
        <h1>Dashboard Analitik P2TL</h1>
        <p>Target operasi, wilayah, drift model, dan eksplorasi data.</p>
      </div>
      <PLNLogo composition="sekunder" size="sm" subtext="UID JAWA BARAT" />
    </header>
    <main className="analytics-content">
      <div className="prototype-banner"><span><strong>Mode prototipe.</strong> Tabel target operasi dan sebagian metrik memakai data contoh bila API tidak tersedia.</span></div>
      {notice && <div className="inline-notice notice-success" role="status">{notice}</div>}
      {kpiMetrics && <KPICards metrics={kpiMetrics} />}
      {activeTab === 'OPERASIONAL' && <TargetOperationTable customers={examplePredictions} onSelectCustomerForFeedback={setSelectedIdpel} />}
      {activeTab === 'GIS' && <GeospatialMap />}
      {activeTab === 'MLOPS' && driftMetrics && <DriftMonitoringChart driftData={driftMetrics} onRefresh={loadData} />}
      {activeTab === 'EDA' && <EDAAnalyticsView />}
    </main>
    {selectedIdpel && <FeedbackLoopModal idpel={selectedIdpel} isOpen onClose={() => setSelectedIdpel(null)} onSuccess={() => { setNotice('Data umpan balik berhasil dikirim.'); loadData(); }} />}
  </div></AuthGate>;
}
