import Head from 'next/head';
import { P2TLUploadDashboard } from '../components/P2TLUploadDashboard';
import { AuthGate } from '../components/AuthGate';

export default function Home() {
  return (
    <>
      <Head>
        <title>Upload Data Pemeriksaan P2TL | PLN UID Jawa Barat</title>
        <meta name="description" content="Dashboard petugas P2TL untuk mengelola data pemeriksaan dan dokumen NTL." />
      </Head>
      <AuthGate><P2TLUploadDashboard /></AuthGate>
    </>
  );
}
