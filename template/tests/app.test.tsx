import { afterEach, beforeEach, expect, it } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import '../src/setup'
import { App } from '../src/App'
beforeEach(() => localStorage.clear()); afterEach(cleanup)
it('opens, and Settings changes the theme', () => {
  render(<App />); expect(screen.getByRole('region', { name: 'Home' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Settings' })); fireEvent.click(screen.getByRole('radio', { name: 'Dark' }))
  expect(document.documentElement.dataset.theme).toBe('dark')
})
