"use client";

export function WaveBackground() {
  return (
    <div className="fixed inset-0 z-0 overflow-hidden pointer-events-none" aria-hidden="true">
      <img
        src="/images/bg.jpg"
        alt=""
        className="absolute inset-0 w-full h-full object-cover object-center scale-[1.01]"
      />
      <div className="absolute inset-0 bg-[#060911]/75 backdrop-blur-[2px]" />
      <div className="noise-overlay" />
    </div>
  );
}
