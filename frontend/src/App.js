import { Tabs } from "./components/generic/tabs/tabs";
import Calculator from "./components/calculator/calculator";
import Orders from "./components/orders/orders";
import ReferenceValues from "./components/references/reference-values";
import ReferencesEquipment from "./components/references/references-equipment";
import ReferencesMaterials from "./components/references/references-materials";
import ReferencesStaff from "./components/references/references-staff";
import Auth from "./components/auth/auth";
import { CatalogProvider, useCatalogLoad } from "./hooks/useCatalogs";
import { AuthSessionProvider, useAuthSession } from "./components/auth/auth-session";
import { visibleTabs } from "./components/auth/models/visible-tabs";

function CalculatorPanel() {
  const { catalogLoadState } = useCatalogLoad();
  return <Calculator catalogLoadState={catalogLoadState} />;
}

function OrdersPanel() {
  const { catalogLoadState } = useCatalogLoad();
  return <Orders catalogLoadState={catalogLoadState} />;
}

const TABS = [
  { id: "calculator", label: "Калькулятор", Content: CalculatorPanel },
  { id: "orders", label: "Заказы", Content: OrdersPanel },
  {
    id: "references-equipment",
    label: "Оборудование",
    Content: ReferencesEquipment,
  },
  { id: "references-staff", label: "Персонал", Content: ReferencesStaff },
  {
    id: "references-materials",
    label: "Материалы",
    Content: ReferencesMaterials,
  },
  { id: "reference-values", label: "Значения", Content: ReferenceValues },
  { id: "auth", label: "Вход", Content: Auth },
];

function AppTabs() {
  const { isAuthenticated, role } = useAuthSession();
  const tabs = visibleTabs(TABS, { isAuthenticated, role });
  const isTabDisabled = (id) => !isAuthenticated && id !== "auth";

  return (
    <Tabs
      tabs={tabs}
      defaultSelectedId="auth"
      isTabDisabled={isTabDisabled}
    />
  );
}

function CatalogGate({ children }) {
  const { role } = useAuthSession();
  const catalogsEnabled = role === "sales-manager" || role === "engineer";
  return <CatalogProvider enabled={catalogsEnabled}>{children}</CatalogProvider>;
}

function App() {
  return (
    <AuthSessionProvider>
      <CatalogGate>
        <AppTabs />
      </CatalogGate>
    </AuthSessionProvider>
  );
}

export default App;
