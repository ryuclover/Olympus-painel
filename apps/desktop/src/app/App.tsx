import { AppRoutes } from "./routes";
import { LoginScreen } from "../features/auth/LoginScreen";
import { useAuth } from "../features/auth/useAuth";

export function App() {
  const { usuario } = useAuth();

  if (!usuario) {
    return <LoginScreen />;
  }

  return <AppRoutes />;
}

export default App;
