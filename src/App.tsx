import { HashRouter, Routes, Route } from "react-router-dom";
import { AppShell } from "./components/layout/AppShell";
import { BuscarLeads } from "./pages/BuscarLeads";
import { Dashboard } from "./pages/Dashboard";
import { Mensagens } from "./pages/Mensagens";
import { Leads } from "./pages/Leads";
import { ContratosList } from "./pages/contratos/ContratosList";
import { ContratoWizard } from "./pages/contratos/ContratoWizard";
import { ContratoView } from "./pages/contratos/ContratoView";
import { Automacoes } from "./pages/Automacoes";
import { Logs } from "./pages/Logs";
import { AgenteIA } from "./pages/AgenteIA";
import { Reunioes } from "./pages/Reunioes";
import { LoginScreen } from "./pages/LoginScreen";
import { useAuth } from "./contexts/AuthContext";

export function App() {
  const { usuario, carregando } = useAuth();

  if (carregando) {
    return (
      <div
        style={{
          minHeight: "100vh",
          background: "#0a0d14",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: "#9ca3af",
        }}
      >
        Carregando Olympus...
      </div>
    );
  }

  if (!usuario) {
    return <LoginScreen />;
  }

  return (
    <HashRouter>
      <Routes>
        <Route path="/" element={<AppShell />}>
          <Route index element={<BuscarLeads />} />
          <Route path="agente" element={<AgenteIA />} />
          <Route path="leads" element={<Leads />} />
          <Route path="reunioes" element={<Reunioes />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="mensagens" element={<Mensagens />} />
          <Route path="contratos" element={<ContratosList />} />
          <Route path="contratos/novo" element={<ContratoWizard />} />
          <Route path="contratos/:id" element={<ContratoView />} />
          <Route path="automacoes" element={<Automacoes />} />
          <Route path="logs" element={<Logs />} />
          <Route
            path="*"
            element={
              <div style={{ padding: 20 }}>
                <h2>Em construção</h2>
              </div>
            }
          />
        </Route>
      </Routes>
    </HashRouter>
  );
}

export default App;
