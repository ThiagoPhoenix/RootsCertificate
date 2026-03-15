import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { equipmentService } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import type { Equipment, EquipmentCategory } from '../types'
import { CATEGORY_LABELS } from '../types'

const CATEGORIES: EquipmentCategory[] = ['SAFETY', 'NAVIGATION', 'CLASSIFICATION', 'OTHER']

export default function EquipmentsPage() {
  const [equipments, setEquipments] = useState<Equipment[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const { role } = useAuth()
  const navigate = useNavigate()

  const canEdit = role === 'ADMIN' || role === 'EDITOR'

  useEffect(() => {
    equipmentService.list().then(setEquipments).finally(() => setLoading(false))
  }, [])

  async function handleCreate(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const data = new FormData(form)
    const created = await equipmentService.create({
      name: data.get('name') as string,
      serial_number: data.get('serial_number') as string,
      manufacturer: data.get('manufacturer') as string,
      location_onboard: data.get('location_onboard') as string,
      category: data.get('category') as string,
    })
    setEquipments((prev) => [...prev, created])
    setShowForm(false)
    form.reset()
  }

  return (
    <div className="page">
      <header className="page-header">
        <h2>Equipamentos</h2>
        <div>
          {canEdit && (
            <button onClick={() => setShowForm(!showForm)}>
              {showForm ? 'Cancelar' : '+ Novo Equipamento'}
            </button>
          )}
          <button className="btn-secondary" onClick={() => navigate('/')}>Voltar</button>
        </div>
      </header>

      {showForm && (
        <form onSubmit={handleCreate} className="form-card">
          <h3>Novo Equipamento</h3>
          <label>Nome <input name="name" required /></label>
          <label>Número de Série <input name="serial_number" required /></label>
          <label>Fabricante <input name="manufacturer" required /></label>
          <label>Localização a Bordo <input name="location_onboard" required /></label>
          <label>
            Categoria
            <select name="category" required>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>{CATEGORY_LABELS[c]}</option>
              ))}
            </select>
          </label>
          <button type="submit">Salvar</button>
        </form>
      )}

      {loading ? (
        <p>Carregando...</p>
      ) : equipments.length === 0 ? (
        <p>Nenhum equipamento cadastrado.</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Nome</th>
              <th>Nº Série</th>
              <th>Fabricante</th>
              <th>Localização</th>
              <th>Categoria</th>
            </tr>
          </thead>
          <tbody>
            {equipments.map((eq) => (
              <tr key={eq.id}>
                <td>{eq.name}</td>
                <td>{eq.serial_number}</td>
                <td>{eq.manufacturer}</td>
                <td>{eq.location_onboard}</td>
                <td>{CATEGORY_LABELS[eq.category]}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
