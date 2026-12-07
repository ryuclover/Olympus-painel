import { lazy, Suspense } from "react";
import { HashRouter, Routes, Route, Navigate } from "react-router-dom";
import { AppShell } from "../shared/components/layout/AppShell";

const BuscarLeadsPage = lazy(() =>
  import("../features/busca/BuscarLeadsPage").then((m) => ({ default: m.BuscarLeads }))
);
const AgenteIAPage = lazy(() =>
  import("../features/agente/AgenteIAPage").then((m) => ({ default: m.AgenteIA }))
);
const LeadsPage = lazy(() =>
  import("../features/leads/LeadsPage").then((m) => ({ default: m.Leads }))
);
const ReunioesPage = lazy(() =>
  import("../features/reunioes/ReunioesPage").then((m) => ({ default: m.Reunioes }))
);
const DashboardPage = lazy(() =>
  import("../features/dashboard/DashboardPage").then((m) => ({ default: m.Dashboard }))
);
const MensagensPage = lazy(() =>
  import("../features/mensagens/MensagensPage").then((m) => ({ default: m.Mensagens }))
);
const ContratosList = lazy(() =>
  import("../features/contratos/ContratosList").then((m) => ({ default: m.ContratosList }))
);
const ContratoWizard = lazy(() =>
  import("../features/contratos/ContratoWizard").then((m) => ({ default: m.ContratoWizard }))
);
const ContratoView = lazy(() =>
  import("../features/contratos/ContratoView").then((m) => ({ default: m.ContratoView }))
);
const AutomacoesPage = lazy(() =>
  import("../features/automacoes/AutomacoesPage").then((m) => ({ default: m.Automacoes }))
);
const LogsPage = lazy(() =>
  import("../features/logs/LogsPage").then((m) => ({ default: m.Logs }))
);

function RouteFallback() {
  return (
    <div style={{ padding: 24, color: "var(--text-muted)", fontSize: "0.9rem" }}>
      Carregando módulo...
    </div>
  );
}

export function AppRoutes() {
  return (
    <HashRouter>
      <Suspense fallback={<RouteFallback />}>
        <Routes>
          <Route path="/" element={<AppShell />}>
            <Route index element={<BuscarLeadsPage />} />
            <Route path="agente" element={<AgenteIAPage />} />
            <Route path="leads" element={<LeadsPage />} />
            <Route path="reunioes" element={<ReunioesPage />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="mensagens" element={<MensagensPage />} />
            <Route path="contratos" element={<ContratosList />} />
            <Route path="contratos/novo" element={<ContratoWizard />} />
            <Route path="contratos/:id" element={<ContratoView />} />
            <Route path="automacoes" element={<AutomacoesPage />} />
            <Route path="logs" element={<LogsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </Suspense>
    </HashRouter>
  );
}
