import {test,expect} from '@playwright/test'
test('review and reverse',async({page})=>{
 await page.goto('http://127.0.0.1:8139')
 await page.getByText('role grant').click()
 await expect(page.getByText('Source event 42-3')).toBeVisible()
 await page.getByText('Close').click()
 await page.getByRole('button',{name:'Approve'}).click()
 await page.getByText('Rollback',{exact:true}).click()
 await expect(page.locator('b').getByText('rolled back')).toBeVisible()
 await page.setViewportSize({width:375,height:810})
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(375)
})
