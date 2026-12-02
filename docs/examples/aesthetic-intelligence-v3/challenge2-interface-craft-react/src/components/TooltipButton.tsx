import { useEffect, useRef, useState, type ReactNode } from 'react';

// Shared tooltip warm-up timestamp across toolbar siblings:
// first tooltip waits 320ms; moving to an adjacent toolbar control shows instantaneously (0ms).
let lastTooltipClosedAt = 0;

interface TooltipButtonProps {
  label: string;
  shortcut?: string;
  active?: boolean;
  onClick: () => void;
  children: ReactNode;
}

export function TooltipButton({ label, shortcut, active, onClick, children }: TooltipButtonProps) {
  const [open, setOpen] = useState(false);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) window.clearTimeout(timerRef.current);
    };
  }, []);

  function handleEnter() {
    const warmed = performance.now() - lastTooltipClosedAt < 450;
    if (warmed) {
      setOpen(true);
    } else {
      timerRef.current = window.setTimeout(() => setOpen(true), 320);
    }
  }

  function handleLeave() {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    if (open) lastTooltipClosedAt = performance.now();
    setOpen(false);
  }

  return (
    <div className="tooltip-anchor" onMouseEnter={handleEnter} onMouseLeave={handleLeave}>
      <button
        type="button"
        className={`icon-btn ${active ? 'is-active' : ''}`}
        aria-label={label}
        aria-pressed={active}
        onClick={onClick}
        onFocus={() => setOpen(true)}
        onBlur={handleLeave}
      >
        {children}
      </button>
      {open && (
        <div className="tooltip-bubble" role="tooltip">
          <span>{label}</span>
          {shortcut && <kbd>{shortcut}</kbd>}
        </div>
      )}
    </div>
  );
}
