import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import App from '../App'

describe('App', () => {
  it('renders without crashing', () => {
    render(<App />)
    expect(screen.getByText('ASOS')).toBeDefined()
  })

  it('renders all 8 panel slots', () => {
    const { container } = render(<App />)
    const panels = container.querySelectorAll('.panel')
    expect(panels.length).toBe(8)
  })

  it('renders the theater map panel', () => {
    const { container } = render(<App />)
    const theaterPanel = container.querySelector('[data-panel="live-theater"]')
    expect(theaterPanel).toBeDefined()
  })
})
