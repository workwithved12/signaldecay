"use client";

import { useEffect, useRef, useState } from "react";

export function CustomCursor() {
  const [visible, setVisible] = useState(false);
  const [hovering, setHovering] = useState(false);
  const [isTouch, setIsTouch] = useState(false);
  const targetRef = useRef({ x: -100, y: -100 });
  const currentRef = useRef({ x: -100, y: -100, angle: 0 });
  const elRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const coarse = window.matchMedia("(pointer: coarse)").matches || "ontouchstart" in window;
    if (coarse) {
      setIsTouch(true);
      return;
    }

    let rafId = 0;
    const animate = () => {
      const dx = targetRef.current.x - currentRef.current.x;
      const dy = targetRef.current.y - currentRef.current.y;
      currentRef.current.x += dx * 0.18;
      currentRef.current.y += dy * 0.18;

      if (Math.hypot(dx, dy) > 0.4) {
        currentRef.current.angle = (Math.atan2(dy, dx) * 180) / Math.PI + 90;
      }

      if (elRef.current) {
        elRef.current.style.transform = `translate3d(${currentRef.current.x - 16}px, ${
          currentRef.current.y - 16
        }px, 0) rotate(${currentRef.current.angle}deg) scale(${hovering ? 1.25 : 1})`;
      }
      rafId = requestAnimationFrame(animate);
    };

    const onMove = (e: MouseEvent) => {
      targetRef.current = { x: e.clientX, y: e.clientY };
      setVisible(true);
      const target = e.target as HTMLElement | null;
      setHovering(Boolean(target?.closest("a, button, [role='button'], input, select")));
    };

    const onLeave = () => setVisible(false);

    window.addEventListener("mousemove", onMove, { passive: true });
    document.addEventListener("mouseleave", onLeave);
    rafId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("mousemove", onMove);
      document.removeEventListener("mouseleave", onLeave);
    };
  }, [hovering]);

  if (isTouch || !visible) return null;

  return (
    <div
      ref={elRef}
      className="fixed top-0 left-0 z-50 pointer-events-none hidden md:block transition-opacity duration-150"
      aria-hidden="true"
    >
      <svg
        width="32"
        height="32"
        viewBox="0 0 32 32"
        fill="none"
        className="drop-shadow-[0_0_8px_rgba(56,189,248,0.45)]"
      >
        {/* Abdomen & Cephalothorax */}
        <ellipse cx="16" cy="20" rx="3.2" ry="4.4" fill="#0f172a" stroke="#7dd3fc" strokeWidth="1.1" />
        <circle cx="16" cy="13.5" r="2.2" fill="#0f172a" stroke="#7dd3fc" strokeWidth="1.1" />
        {/* Legs */}
        <path
          d="M14 12.5 L9 8 L6 10 M18 12.5 L23 8 L26 10 M13.5 14 L7.5 13 L4.5 16 M18.5 14 L24.5 13 L27.5 16 M13.5 16 L8 18 L5.5 22 M18.5 16 L24 18 L26.5 22 M14 18 L9.5 23 L7.5 27 M18 18 L22.5 23 L24.5 27"
          stroke={hovering ? "#38bdf8" : "#94a3b8"}
          strokeWidth="1.15"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}
