import { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'

const MAP_STYLE = import.meta.env.VITE_MAP_STYLE ?? 'https://demotiles.maplibre.org/style.json'

const THEATER_CENTER: [number, number] = [44.4, 33.3]
const THEATER_ZOOM = 9

export default function TheaterMap() {
  const containerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<maplibregl.Map | null>(null)

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: MAP_STYLE,
      center: THEATER_CENTER,
      zoom: THEATER_ZOOM,
      attributionControl: false,
    })

    map.on('load', () => {
      map.addSource('assets', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('teams', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('exclusion-zones', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      map.addSource('coverage', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
    })

    mapRef.current = map

    return () => {
      map.remove()
      mapRef.current = null
    }
  }, [])

  return <div ref={containerRef} className="theater-map" style={{ width: '100%', height: '100%' }} />
}
