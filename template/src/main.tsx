import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/manrope/wght.css'
import './tokens.css'
import '../kit/ui/kit.css'
import './app.css'
import { applyTheme, savedTheme } from '../kit/ui'
import './setup'
import { App } from './App'

applyTheme(savedTheme())
createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
