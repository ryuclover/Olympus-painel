import { useState, useEffect } from 'react'
import { LoginPage } from './pages/LoginPage'
import { DashboardAdmin } from './pages/DashboardAdmin'
import { supabase } from './lib/supabase'

interface AdminSessao {
  id?: string
  nome?: string
  email?: string
  cargo?: string
  plano?: string
  status?: string
}

function lerSessaoAdminLocal(): AdminSessao | null {
  const sessaoSalva = localStorage.getItem('olympus_admin_session')
  if (!sessaoSalva) return null
  try {
    const adminObj = JSON.parse(sessaoSalva) as AdminSessao
    if (adminObj && (adminObj.cargo === 'superadmin' || adminObj.cargo === 'admin')) {
      return adminObj
    }
  } catch {
    localStorage.removeItem('olympus_admin_session')
  }
  return null
}

export function App() {
  const [usuario, setUsuario] = useState<AdminSessao | null>(lerSessaoAdminLocal)
  const [carregando, setCarregando] = useState(() => !lerSessaoAdminLocal() && Boolean(supabase))

  useEffect(() => {
    if (usuario || !supabase) {
      return
    }
    const cliente = supabase

    const aplicarSessao = async (email: string | undefined) => {
      if (!email) return
      try {
        const { data, error } = await cliente
          .from('usuarios')
          .select('id, nome, email, cargo, plano, status')
          .eq('email', email)
          .in('cargo', ['admin', 'superadmin'])
          .eq('status', 'ativo')
          .maybeSingle()

        if (error || !data) {
          return
        }

        setUsuario(data)
        localStorage.setItem('olympus_admin_session', JSON.stringify(data))
      } catch (err) {
        console.warn('Erro ao validar perfil de admin:', err)
      }
    }

    const carregarSessao = async () => {
      try {
        const { data: { session } } = await cliente.auth.getSession()
        await aplicarSessao(session?.user?.email)
      } catch (err) {
        console.warn('Erro ao checar sessão remota Supabase:', err)
      } finally {
        setCarregando(false)
      }
    }

    void carregarSessao()
    const { data: listener } = cliente.auth.onAuthStateChange((_event, session) => {
      void aplicarSessao(session?.user?.email)
    })

    return () => listener.subscription.unsubscribe()
  }, [usuario])

  const handleLogout = async () => {
    localStorage.removeItem('olympus_admin_session')
    try {
      await supabase?.auth.signOut()
    } catch {}
    setUsuario(null)
  }

  if (carregando) return null

  if (!usuario) {
    return <LoginPage onLoginSuccess={setUsuario} />
  }

  return <DashboardAdmin usuarioLogado={usuario} onLogout={handleLogout} />
}

export default App
