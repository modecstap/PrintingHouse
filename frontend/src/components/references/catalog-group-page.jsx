import CatalogPanel from "./catalog-panel";
import pageStyles from "../generic/page/page.module.css";
import { useCatalogLoad } from "../../hooks/useCatalogs";

function panelListState(def, { status, catalogs, errors, message }) {
  const wholeFailure = status === "error" && Object.keys(errors).length === 0;
  const listError = errors[def.key] ?? (wholeFailure ? message : null);
  return {
    rows: catalogs[def.key] ?? [],
    listStatus: status === "loading" ? "loading" : listError ? "error" : "success",
    listError,
  };
}

export default function CatalogGroupPage({ title, catalogs, children }) {
  const { catalogLoadState } = useCatalogLoad();
  return (
    <div className={pageStyles.page}>
      <div className={pageStyles.pageTitle}>
        <h1>{title}</h1>
      </div>
      {children}
      {catalogs.map((def) => (
        <CatalogPanel
          key={def.key}
          def={def}
          {...panelListState(def, catalogLoadState)}
        />
      ))}
    </div>
  );
}
