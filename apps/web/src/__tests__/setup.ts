import { vi } from 'vitest'

if (typeof window !== 'undefined') {
  window.URL.createObjectURL = () => 'blob:mock'
  window.URL.revokeObjectURL = () => {}

  HTMLCanvasElement.prototype.getContext = (() => null) as typeof HTMLCanvasElement.prototype.getContext
}

vi.mock('maplibre-gl', () => {
  const MockMap = vi.fn().mockImplementation(() => ({
    on: vi.fn(),
    remove: vi.fn(),
    addSource: vi.fn(),
    addLayer: vi.fn(),
    getSource: vi.fn(),
    setCenter: vi.fn(),
    setZoom: vi.fn(),
    resize: vi.fn(),
  }))

  const MockPopup = vi.fn().mockImplementation(() => ({
    setLngLat: vi.fn().mockReturnThis(),
    setHTML: vi.fn().mockReturnThis(),
    addTo: vi.fn().mockReturnThis(),
    remove: vi.fn(),
  }))

  return {
    default: { Map: MockMap, Popup: MockPopup },
    Map: MockMap,
    Popup: MockPopup,
  }
})
