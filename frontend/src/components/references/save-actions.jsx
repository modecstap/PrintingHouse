import Button from "../generic/button/button";
import styles from "./references.module.css";

export default function SaveActions({
  loading,
  onSave,
  saveError,
  children,
}) {
  return (
    <>
      <div className={styles.buttonRow}>
        <Button type="button" disabled={loading} onClick={onSave}>
          Сохранить
        </Button>
        {children}
      </div>
      {saveError && <div role="alert">{saveError}</div>}
    </>
  );
}