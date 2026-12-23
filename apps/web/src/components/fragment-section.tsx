"use client";

import { type ReactNode, useEffect, useRef } from "react";

/** A streamed section can arrive after the browser's initial fragment lookup. */
export function FragmentSection({ id, label, className, children }: {
  id: string;
  label: string;
  className: string;
  children: ReactNode;
}) {
  const target = useRef<HTMLElement>(null);
  useEffect(() => {
    if (location.hash !== "#" + id) return;
    const frame = requestAnimationFrame(() => {
      const section = target.current;
      if (!section || location.hash !== "#" + id) return;
      // A person may already have moved to a field or to another control.
      if (document.activeElement !== document.body && document.activeElement !== section.closest("main")) return;
      section.focus({ preventScroll: true });
      if (document.activeElement === section) section.scrollIntoView({ block: "start", behavior: "instant" });
    });
    return () => cancelAnimationFrame(frame);
  }, [id]);
  return <section ref={target} id={id} aria-label={label} tabIndex={-1} className={className}>{children}</section>;
}
