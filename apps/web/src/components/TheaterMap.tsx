import { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { useSimStore } from '../store/useSimStore'

const MAP_STYLE = import.meta.env.VITE_MAP_STYLE ?? 'https://demotiles.maplibre.org/style.json'

const THEATER_CENTER: [number, number] = [44.4, 33.3]
const THEATER_ZOOM = 9

function gridToLngLat(x: number, y: number): [number, number] {
  return [44.4 + (x - 50) * 0.005, 33.3 + (y - 50) * 0.005]
}

export default function TheaterMap() {
  const containerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<maplibregl.Map | null>(null)
  const popupRef = useRef<maplibregl.Popup | null>(null)
  const assets = useSimStore((s) => s.assets)
  const activeTeamFilter = useSimStore((s) => s.activeTeamFilter)

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: MAP_STYLE,
      center: THEATER_CENTER,
      zoom: THEATER_ZOOM,
      attributionControl: false,
    })

    popupRef.current = new maplibregl.Popup({ closeButton: false, closeOnClick: false })

    map.on('load', () => {
      map.addSource('assets', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('teams', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('exclusion-zones', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('coverage', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })

      map.addLayer({
        id: 'asset-circles',
        type: 'circle',
        source: 'assets',
        paint: {
          'circle-radius': ['interpolate', ['linear'], ['get', 'battery'], 0, 4, 1, 10],
          'circle-color': ['match', ['get', 'asset_class'], 'scout', '#3b82f6', 'relay', '#22c55e', 'observer', '#f97316', '#888888'],
          'circle-stroke-width': 1,
          'circle-stroke-color': '#ffffff',
        },
      })

      map.on('mouseenter', 'asset-circles', (e) => {
        map.getCanvas().style.cursor = 'pointer'
        if (e.features && e.features[0]) {
          const props = e.features[0].properties
          const coords = (e.features[0].geometry as GeoJSON.Point).coordinates as [number, number]
          popupRef.current?.setLngLat(coords).setHTML(`<strong>${props?.id ?? 'Unknown'}</strong><br/>${props?.state ?? ''}`).addTo(map)
        }
      })

      map.on('mouseleave', 'asset-circles', () => {
        map.getCanvas().style.cursor = ''
        popupRef.current?.remove()
      })
    })

    mapRef.current = map

    return () => {
      popupRef.current?.remove()
      map.remove()
      mapRef.current = null
    }
  }, [])

  useEffect(() => {
    const map = mapRef.current
    if (!map) return
    const source = map.getSource('assets') as maplibregl.GeoJSONSource | undefined
    if (!source) return

    const filteredAssets = activeTeamFilter
      ? assets.filter((a) => a.team_id === activeTeamFilter)
      : assets

    const features = filteredAssets.map((a) => {
      const [lng, lat] = gridToLngLat(a.position.x, a.position.y)
      return {
        type: 'Feature' as const,
        geometry: { type: 'Point' as const, coordinates: [lng, lat] },
        properties: { id: a.id, asset_class: a.asset_class, battery: a.battery, state: a.state },
      }
    })

    source.setData({ type: 'FeatureCollection', features })
  }, [assets, activeTeamFilter])

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%' }}>
      {activeTeamFilter && (
        <div 
          data-testid="map-filter-badge"
          style={{
            position: 'absolute',
            top: '10px',
            right: '10px',
            zIndex: 10,
            backgroundColor: 'var(--color-accent, #3b82f6)',
            color: 'var(--color-surface, #1e1e1e)',
            padding: '4px 8px',
            borderRadius: '4px',
            fontSize: '12px',
            fontWeight: 'bold',
            boxShadow: '0 2px 4px rgba(0,0,0,0.5)',
            pointerEvents: 'none'
          }}
        >
          FILTER: {activeTeamFilter}
        </div>
      )}
      <div ref={containerRef} className="theater-map" data-testid="theater-map" style={{ width: '100%', height: '100%' }} />
    </div>
  )
}
