import { STAFF_CATALOGS } from "./catalog-defs";
import CatalogGroupPage from "./catalog-group-page";

export default function ReferencesStaff() {
  return <CatalogGroupPage title="Персонал" catalogs={STAFF_CATALOGS} />;
}
