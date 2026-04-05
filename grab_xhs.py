"""连接用户已有的 Chrome 浏览器（保留登录态）来抓取小红书"""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        # 连接到已有 Chrome（需要用 --remote-debugging-port 启动）
        # 或者尝试连接到 browser-use 的 profile Chrome
        try:
            # 方案1：尝试连接默认的 CDP 端口
            browser = await p.chromium.connect_over_cdp("http://localhost:9222")
            print("✅ 成功连接到 Chrome (port 9222)")
        except:
            try:
                # 方案2：尝试其他常见端口
                for port in [9229, 9333, 9444, 9223]:
                    try:
                        browser = await p.chromium.connect_over_cdp(f"http://localhost:{port}")
                        print(f"✅ 成功连接到 Chrome (port {port})")
                        break
                    except:
                        continue
                else:
                    print("❌ 无法连接到任何 Chrome 实例")
                    print("\n请在 Chrome 中访问 chrome://inspect 确认可调试性，或：")
                    print("  1. 关闭所有 Chrome 窗口")
                    print('  2. 用以下命令重启 Chrome:')
                    print(r'    chrome.exe --remote-debugging-port=9222')
                    return
            except Exception as e2:
                print(f"❌ 连接失败: {e2}")
                return
        
        # 获取所有页面/上下文
        contexts = browser.contexts
        print(f"找到 {len(contexts)} 个浏览器上下文")
        
        # 在第一个上下文中创建新页面
        context = contexts[0]
        page = await context.new_page()
        
        # 打开牧之林主页
        print("正在打开小红书...")
        await page.goto('https://www.xiaohongshu.com/user/profile/636c123e000000001a010d58', 
                       wait_until='domcontentloaded', timeout=30000)
        await page.wait_for_timeout(5000)
        
        # 截图
        await page.screenshot(path=r'c:\Users\Twilight\WorkBuddy\20260404233303\pw_xhs_logged.png', full_page=True)
        print("截图保存: pw_xhs_logged.png")
        
        url = page.url
        title = await page.title()
        print(f"URL: {url}")
        print(f"Title: {title}")
        
        # 获取页面上所有可见文本和链接
        content = await page.evaluate('''() => {
            const body = document.body.innerText;
            return {
                textLength: body.length,
                textPreview: body.slice(0, 2000),
                links: Array.from(document.querySelectorAll('a[href*="explore"]')).map(a => ({
                    href: a.href,
                    text: a.textContent.trim().slice(0, 80)
                })).slice(0, 30)
            };
        }''')
        
        print(f"\n页面文本长度: {content['textLength']}")
        print(f"文本预览:\n{content['textPreview'][:1500]}")
        print(f"\n找到 {len(content['links'])} 个笔记链接:")
        for link in content['links']:
            print(f"  - {link['text'][:50]} | {link['href']}")

asyncio.run(main())
