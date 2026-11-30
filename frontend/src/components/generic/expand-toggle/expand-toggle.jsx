import { useState } from "react";
import styles from "./expand-toggle.module.css";

export default function ExpandToggle({
  id,
  "aria-label": ariaLabel,
  children,
}) {
  const [open, setOpen] = useState(false);

  return (
    <div className={styles.root}>
      <button
        type="button"
        className={styles.toggle}
        aria-expanded={open}
        aria-controls={id}
        aria-label={ariaLabel}
        onClick={() => setOpen((value) => !value)}
      >
        <span className={styles.line} />
        <span
          className={open ? styles.chevronOpen : styles.chevron}
          aria-hidden="true"
        />
      </button>
      {open && (
        <div id={id} className={styles.content}>
          {children}
        </div>
      )}
    </div>
  );
}
