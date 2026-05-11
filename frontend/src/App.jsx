import { useState, useEffect } from 'react'
import './App.css'

const USER_ID = 1

function App() {
  const [items, setItems] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [materials, setMaterials] = useState({})
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const [resultModal, setResultModal] = useState(null)

  useEffect(() => {
    fetchItems()
    fetchMaterials()
    fetchLogs()
  }, [])

  const fetchItems = async () => {
    try {
      const res = await fetch('/api/item/list')
      const data = await res.json()
      setItems(data)
    } catch (error) {
      console.error('获取装备列表失败:', error)
    }
  }

  const fetchMaterials = async () => {
    try {
      const res = await fetch(`/api/item/materials/${USER_ID}`)
      const data = await res.json()
      setMaterials(data.materials || {})
    } catch (error) {
      console.error('获取材料失败:', error)
    }
  }

  const fetchLogs = async () => {
    try {
      const res = await fetch(`/api/item/logs/${USER_ID}`)
      const data = await res.json()
      setLogs(data.slice(0, 10))
    } catch (error) {
      console.error('获取日志失败:', error)
    }
  }

  const createTestItems = async () => {
    setLoading(true)
    try {
      await fetch('/api/item/test/create', { method: 'POST' })
      await fetchItems()
    } catch (error) {
      console.error('创建测试数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const toggleSelect = (itemId) => {
    if (selectedIds.includes(itemId)) {
      setSelectedIds(selectedIds.filter(id => id !== itemId))
    } else {
      setSelectedIds([...selectedIds, itemId])
    }
  }

  const selectAll = () => {
    if (selectedIds.length === items.length) {
      setSelectedIds([])
    } else {
      setSelectedIds(items.map(item => item.id))
    }
  }

  const handleDecompose = async () => {
    if (selectedIds.length === 0) {
      alert('请先选择要分解的装备！')
      return
    }

    if (!confirm(`确定要分解选中的 ${selectedIds.length} 件装备吗？`)) {
      return
    }

    setLoading(true)
    try {
      const res = await fetch('/api/item/decompose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          item_ids: selectedIds,
          user_id: USER_ID
        })
      })
      const data = await res.json()

      if (data.success) {
        setResultModal({
          success: true,
          count: data.decomposed_count,
          materials: data.materials,
          message: data.message
        })
        setSelectedIds([])
        await fetchItems()
        await fetchMaterials()
        await fetchLogs()
      }
    } catch (error) {
      console.error('分解失败:', error)
      alert('分解失败，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  const getQualityColor = (itemType) => {
    const colorMap = {
      '武器': '#ff6b6b',
      '护甲': '#4ecdc4',
      '饰品': '#45b7d1',
      '头盔': '#f38181',
      '鞋子': '#aa96da',
      '戒指': '#fcbad3',
      '项链': '#a8d8ea'
    }
    return colorMap[itemType] || '#666'
  }

  const getQualityName = (itemType) => {
    const qualityMap = {
      '武器': '稀有',
      '护甲': '优秀',
      '饰品': '普通',
      '头盔': '优秀',
      '鞋子': '普通',
      '戒指': '优秀',
      '项链': '优秀'
    }
    return qualityMap[itemType] || '普通'
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🎒 装备分解系统</h1>
        <div className="header-actions">
          <button 
            className="btn btn-secondary" 
            onClick={createTestItems}
            disabled={loading}
          >
            生成测试装备
          </button>
        </div>
      </header>

      <main className="main-content">
        <div className="inventory-section">
          <div className="section-header">
            <h2>📦 装备背包</h2>
            <div className="select-controls">
              <button className="btn btn-sm" onClick={selectAll}>
                {selectedIds.length === items.length && items.length > 0 ? '取消全选' : '全选'}
              </button>
              <span className="selected-count">
                已选: {selectedIds.length} / {items.length}
              </span>
            </div>
          </div>

          {items.length === 0 ? (
            <div className="empty-state">
              <p>背包空空如也</p>
              <p className="hint">点击上方"生成测试装备"按钮添加装备</p>
            </div>
          ) : (
            <div className="item-grid">
              {items.map((item) => (
                <div
                  key={item.id}
                  className={`item-card ${selectedIds.includes(item.id) ? 'selected' : ''}`}
                  onClick={() => toggleSelect(item.id)}
                  style={{ borderColor: getQualityColor(item.type) }}
                >
                  <div className="item-checkbox">
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleSelect(item.id)}
                      onClick={(e) => e.stopPropagation()}
                    />
                  </div>
                  <div className="item-icon" style={{ color: getQualityColor(item.type) }}>
                    ⚔️
                  </div>
                  <div className="item-info">
                    <div className="item-name">{item.type}</div>
                    <div 
                      className="item-quality"
                      style={{ color: getQualityColor(item.type) }}
                    >
                      [{getQualityName(item.type)}]
                    </div>
                    <div className="item-stats">
                      <span>等级: {item.level}</span>
                      <span>强化: +{item.refine_value}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="action-bar">
            <button
              className="btn btn-primary btn-lg"
              onClick={handleDecompose}
              disabled={selectedIds.length === 0 || loading}
            >
              🔥 分解选中装备 ({selectedIds.length})
            </button>
          </div>
        </div>

        <div className="sidebar">
          <div className="materials-panel">
            <h2>💎 材料仓库</h2>
            {Object.keys(materials).length === 0 ? (
              <p className="empty-text">暂无材料</p>
            ) : (
              <div className="materials-list">
                {Object.entries(materials).map(([name, count]) => (
                  <div key={name} className="material-item">
                    <span className="material-name">{name}</span>
                    <span className="material-count">x{count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="logs-panel">
            <h2>📜 分解日志</h2>
            {logs.length === 0 ? (
              <p className="empty-text">暂无分解记录</p>
            ) : (
              <div className="logs-list">
                {logs.map((log) => (
                  <div key={log.id} className="log-item">
                    <div className="log-title">
                      分解了 {log.item_type} Lv.{log.item_level}
                    </div>
                    <div className="log-materials">
                      获得: {log.materials_gained}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </main>

      {resultModal && (
        <div className="modal-overlay" onClick={() => setResultModal(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>✨ 分解成功！</h2>
            </div>
            <div className="modal-body">
              <p>成功分解 <strong>{resultModal.count}</strong> 件装备</p>
              <div className="reward-list">
                <h3>获得材料：</h3>
                {Object.entries(resultModal.materials).map(([name, count]) => (
                  <div key={name} className="reward-item">
                    <span>{name}</span>
                    <span className="reward-count">+{count}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="modal-footer">
              <button className="btn btn-primary" onClick={() => setResultModal(null)}>
                确定
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
