import { createContext, useContext } from "react";

export interface UsuarioAutenticado {
  id: string;
  nome: string;
  email: string;
  cargo: string;
  plano: string;
  token?: string;
}

export interface AuthContextType {
  usuario: UsuarioAutenticado | null;
  login: (email: string, senha: string) => Promise<{ ok: boolean; erro?: string }>;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextType>({
  usuario: null,
  login: async () => ({ ok: false }),
  logout: () => {},
});

export function useAuth(): AuthContextType {
  return useContext(AuthContext);
}
