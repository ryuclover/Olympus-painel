import React, { useState } from "react";
import { AuthContext, type UsuarioAutenticado } from "./useAuth";

interface UsuarioLocalArmazenado {
  id: string;
  nome: string;
  email: string;
  cargo?: string;
  plano?: string;
  status?: string;
  senha?: string;
}

interface UsuarioSupabaseRow {
  id: string;
  nome: string;
  email: string;
  cargo: string;
  plano: string;
  status?: string;
  expira_em?: string | null;
  senha_hash?: string;
}

function carregarSessaoInicial(): UsuarioAutenticado | null {
  const sessaoSalva = localStorage.getItem("olympus_user_session");
  if (!sessaoSalva) return null;
  try {
    return JSON.parse(sessaoSalva) as UsuarioAutenticado;
  } catch {
    localStorage.removeItem("olympus_user_session");
    return null;
  }
}

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [usuario, setUsuario] = useState<UsuarioAutenticado | null>(carregarSessaoInicial);

  const login = async (email: string, senha: string) => {
    try {
      const emailTrim = email.trim().toLowerCase();
      const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || "";
      const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || "";

      if (supabaseUrl && supabaseAnonKey) {
        try {
          const controller = new AbortController();
          const timeoutId = setTimeout(() => controller.abort(), 3500);

          const resp = await fetch(
            `${supabaseUrl}/rest/v1/usuarios?email=eq.${encodeURIComponent(emailTrim)}&select=*`,
            {
              headers: {
                apikey: supabaseAnonKey,
                Authorization: `Bearer ${supabaseAnonKey}`,
              },
              signal: controller.signal,
            }
          );
          clearTimeout(timeoutId);

          if (resp.ok) {
            const data = (await resp.json()) as UsuarioSupabaseRow[];
            if (Array.isArray(data) && data.length > 0) {
              const userDb = data[0];
              if (userDb.status === "bloqueado") {
                return {
                  ok: false,
                  erro: "Esta conta foi bloqueada ou cancelada pelo administrador.",
                };
              }
              if (userDb.expira_em && new Date(userDb.expira_em) < new Date()) {
                return {
                  ok: false,
                  erro: "Sua licença expirou. Entre em contato com o suporte para renovar.",
                };
              }
              if (userDb.senha_hash === senha) {
                const userObj: UsuarioAutenticado = {
                  id: userDb.id,
                  nome: userDb.nome,
                  email: userDb.email,
                  cargo: userDb.cargo,
                  plano: userDb.plano,
                  token: `jwt-${userDb.id}-${Date.now()}`,
                };
                localStorage.setItem("olympus_user_session", JSON.stringify(userObj));
                setUsuario(userObj);
                return { ok: true };
              }
            }
          }
        } catch (fetchErr) {
          console.warn("Servidor Supabase remoto inacessível, consultando banco local:", fetchErr);
        }
      }

      const usuariosLocais = localStorage.getItem("olympus_usuarios_local");
      if (usuariosLocais) {
        try {
          const lista = JSON.parse(usuariosLocais) as UsuarioLocalArmazenado[];
          const achou = lista.find((u) => u.email.toLowerCase() === emailTrim);
          if (achou) {
            if (achou.status === "bloqueado") {
              return { ok: false, erro: "Conta bloqueada no painel admin." };
            }
            if (achou.senha && achou.senha !== senha) {
              return { ok: false, erro: "Senha incorreta para esta conta." };
            }
            const userObj: UsuarioAutenticado = {
              id: achou.id,
              nome: achou.nome,
              email: achou.email,
              cargo: achou.cargo || "membro",
              plano: achou.plano || "pro",
            };
            localStorage.setItem("olympus_user_session", JSON.stringify(userObj));
            setUsuario(userObj);
            return { ok: true };
          }
        } catch {
          // Ignora storage local corrompido
        }
      }

      return { ok: false, erro: "E-mail ou senha incorretos. Verifique suas credenciais." };
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Erro ao processar autenticação.";
      return { ok: false, erro: msg };
    }
  };

  const logout = () => {
    localStorage.removeItem("olympus_user_session");
    setUsuario(null);
  };

  return (
    <AuthContext.Provider value={{ usuario, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};
