import Button from "../button/button";
import styles from "./modal.module.css";

const Modal = ({ children, onClose, size = "medium" }) => (
  <div className={styles.overlay} onClick={onClose}>
    <div
      className={`${styles.dialog} ${size === "large" ? styles.large : ""}`}
      onClick={(e) => e.stopPropagation()}
    >
      <div className={styles.close}>
        <Button type="button" onClick={onClose}>
          ✖
        </Button>
      </div>
      {children}
    </div>
  </div>
);

export default Modal;
