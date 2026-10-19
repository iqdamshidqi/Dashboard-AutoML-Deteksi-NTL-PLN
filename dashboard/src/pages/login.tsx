import React, { FormEvent, useEffect, useState } from 'react';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { ArrowRight, LockKeyhole, ShieldCheck } from 'lucide-react';
import { PLNLogo } from '../components/PLNLogo';
import { isAuthenticated, signIn } from '../services/auth';

export default function Login() {
  const router = useRouter();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  useEffect(() => { if (isAuthenticated()) router.replace('/'); }, [router]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!signIn(username, password)) {
      setError('Username atau kata sandi tidak sesuai.');
      return;
    }
    router.replace('/');
  };

  return <div className="login-page">
    <Head><title>Masuk | Portal Petugas P2TL</title></Head>
    <div className="login-card">
      <PLNLogo composition="sekunder" size="md" subtext="UID JAWA BARAT" />
      <div className="login-heading"><div className="login-icon"><LockKeyhole size={20} /></div><div><h1>Masuk ke Portal P2TL</h1><p>Gunakan akun petugas untuk mengakses aplikasi.</p></div></div>
      <form onSubmit={submit} noValidate>
        <label className="login-field"><span>Username</span><input autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Masukkan username" /></label>
        <label className="login-field"><span>Kata sandi</span><input type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Masukkan kata sandi" /></label>
        {error && <p className="login-error" role="alert">{error}</p>}
        <button className="button button-primary login-submit" type="submit">Masuk <ArrowRight size={16} /></button>
      </form>
      <div className="login-demo"><ShieldCheck size={15} /><span>Demo prototipe: <strong>petugas</strong> / <strong>p2tl2025</strong></span></div>
    </div>
  </div>;
}
