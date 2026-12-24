import {defineConfig} from '@playwright/test'
export default defineConfig({use:{channel:'chrome'},webServer:{command:'uv run python store.py && uv run uvicorn app:app --port 8139',url:'http://127.0.0.1:8139',env:{LAB_DB:'browser-'+Date.now()+'.db'}}})
