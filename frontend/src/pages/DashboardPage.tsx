import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function DashboardPage() {
  const { userName, role, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="page">
      <header className="page-header">
        <h1>RootsCertificate</h1>
        <div className="user-info">
          <span>{userName}</span>
          <span className="role-badge">{role}</span>
          <button onClick={logout} className="btn-secondary">Sair</button>
        </div>
      </header>

      <main>
        <h2>Dashboard</h2>
        <div className="nav-cards">
          <button className="nav-card" onClick={() => navigate('/equipments')}>
            <span className="nav-card-title">Equipamentos</span>
            <span className="nav-card-desc">Gerencie a ficha dos equipamentos</span>
          </button>
        </div>
      </main>
    </div>
  )
}
