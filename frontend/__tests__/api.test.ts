import { describe, expect, it } from 'vitest';
import { API_URL } from '../lib/api';
describe('api config',()=>{it('has default api url',()=>{expect(API_URL).toContain('http')})})
