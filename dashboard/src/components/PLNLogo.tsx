import React from 'react';

interface PLNLogoProps {
  /**
   * Layout format based on PLN Guidebook:
   * - 'primer': Komposisi Primer / Vertikal (Logogram di atas, Logotype di bawah)
   * - 'sekunder': Komposisi Sekunder / Horizontal (Logogram di kiri, Logotype di kanan)
   * - 'mark-only': Hanya Logogram (Persegi Kuning, 3 Gelombang Biru, Petir Merah)
   */
  composition?: 'primer' | 'sekunder' | 'mark-only';
  size?: 'sm' | 'md' | 'lg' | 'xl' | number;
  subtext?: string;
  inverted?: boolean; // For dark / gradient background (white logotype per Guidebook p.21-22)
  className?: string;
}

/**
 * Official PLN Logogram
 * Kuning: Pantone 803 C (#FFFF00 / #FFE600)
 * Biru: Pantone 2995 C (#00AFF0)
 * Merah: Pantone Red 032 C (#FF0000 / #EE2E24)
 */
export const PLNLogogram: React.FC<{ size?: number; className?: string }> = ({
  size = 40,
  className = ''
}) => {
  return (
    <div
      className={`inline-block relative overflow-hidden flex-shrink-0 select-none ${className}`}
      style={{
        width: size,
        height: size,
        borderRadius: Math.max(3, Math.round(size * 0.08)),
        boxShadow: '0 2px 6px rgba(0,0,0,0.08)'
      }}
    >
      <img
        src="/pln-logo.png"
        alt="Logo PLN"
        width={size}
        height={size}
        className="w-full h-full object-contain block"
      />
    </div>
  );
};

/**
 * Official PLN Tri-Color Graphic Accent Stripe
 * Follows the corporate visual identity from Guidebook p.1, 28, 29, 34, 35, 79:
 * 3 parallel diagonal bars in:
 * - Corporate Dark Cyan (Pantone 7477 C, #035B71)
 * - Corporate Toska / Cyan (Pantone 3135 C, #00A2B9)
 * - PLN Yellow (Pantone 803 C, #FFFF00)
 */
export const PLNAccentStripe: React.FC<{ height?: number; className?: string }> = ({
  height = 14,
  className = ''
}) => {
  return (
    <svg
      height={height}
      viewBox="0 0 160 20"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={`inline-block ${className}`}
      aria-hidden="true"
    >
      {/* Dark Cyan Bar */}
      <polygon points="12,20 28,0 48,0 32,20" fill="#035B71" />
      {/* Light Cyan / Toska Bar */}
      <polygon points="36,20 52,0 72,0 56,20" fill="#00A2B9" />
      {/* PLN Yellow Accent */}
      <polygon points="60,20 76,0 88,0 72,20" fill="#FFFF00" />
      {/* Trailing Cyan Line */}
      <polygon points="76,14 160,14 160,20 70,20" fill="#00A2B9" opacity="0.8" />
    </svg>
  );
};

/**
 * Complete PLN Brand Logo Component
 * Implements both Primer (Vertical) and Sekunder (Horizontal) compositions
 * with exact Myriad Pro typography guidelines.
 */
export const PLNLogo: React.FC<PLNLogoProps> = ({
  composition = 'sekunder',
  size = 'md',
  subtext = 'UID JAWA BARAT',
  inverted = false,
  className = ''
}) => {
  const pixelSize = typeof size === 'number'
    ? size
    : size === 'sm' ? 28
    : size === 'md' ? 36
    : size === 'lg' ? 48
    : 64;

  if (composition === 'mark-only') {
    return <PLNLogogram size={pixelSize} className={className} />;
  }

  const logotypeColor = inverted ? '#FFFFFF' : '#00AFF0';
  const subtextColor = inverted ? 'rgba(255,255,255,0.85)' : '#5E6C84';

  if (composition === 'primer') {
    return (
      <div className={`inline-flex flex-col items-center text-center gap-1.5 ${className}`}>
        <PLNLogogram size={pixelSize} />
        <div className="flex flex-col items-center">
          <span
            className="font-bold tracking-tight leading-none select-none"
            style={{
              fontFamily: '"Myriad Pro", "Segoe UI", Arial, sans-serif',
              fontSize: Math.round(pixelSize * 0.44),
              color: logotypeColor,
              letterSpacing: '0.04em'
            }}
          >
            PLN
          </span>
          {subtext && (
            <span
              className="font-bold uppercase tracking-wider leading-tight mt-0.5 select-none"
              style={{
                fontFamily: '"Myriad Pro", "Segoe UI", Arial, sans-serif',
                fontSize: Math.max(9, Math.round(pixelSize * 0.22)),
                color: subtextColor,
                letterSpacing: '0.08em'
              }}
            >
              {subtext}
            </span>
          )}
        </div>
      </div>
    );
  }

  // Sekunder (Horizontal) - default
  return (
    <div className={`inline-flex items-center gap-2.5 ${className}`}>
      <PLNLogogram size={pixelSize} />
      <div className="flex flex-col justify-center">
        <span
          className="font-bold tracking-tight leading-none select-none"
          style={{
            fontFamily: '"Myriad Pro", "Segoe UI", Arial, sans-serif',
            fontSize: Math.round(pixelSize * 0.52),
            color: logotypeColor,
            letterSpacing: '0.03em'
          }}
        >
          PLN
        </span>
        {subtext && (
          <span
            className="font-bold uppercase tracking-wider leading-tight mt-0.5 select-none"
            style={{
              fontFamily: '"Myriad Pro", "Segoe UI", Arial, sans-serif',
              fontSize: Math.max(8.5, Math.round(pixelSize * 0.24)),
              color: subtextColor,
              letterSpacing: '0.08em'
            }}
          >
            {subtext}
          </span>
        )}
      </div>
    </div>
  );
};

export default PLNLogo;
