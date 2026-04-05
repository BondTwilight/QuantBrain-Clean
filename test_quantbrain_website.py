import requests
import time
from datetime import datetime

def test_quantbrain_website():
    """测试QuantBrain网站功能"""
    url = "https://bondtwilight-quantbrain.hf.space"
    
    print(f"测试QuantBrain网站: {url}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # 测试网站可访问性
        print("1. 测试网站可访问性...")
        response = requests.get(url, timeout=10)
        print(f"   HTTP状态码: {response.status_code}")
        print(f"   响应大小: {len(response.content)} 字节")
        
        # 检查是否为Streamlit应用
        if "You need to enable JavaScript to run this app" in response.text:
            print("   ✅ 检测到Streamlit应用 (需要JavaScript)")
        else:
            print("   ⚠️ 未检测到标准Streamlit提示")
        
        # 检查页面标题和关键元素
        if "<title>" in response.text:
            title_start = response.text.find("<title>") + 7
            title_end = response.text.find("</title>", title_start)
            if title_end > title_start:
                title = response.text[title_start:title_end].strip()
                print(f"   页面标题: {title}")
        
        # 检查关键功能关键词
        keywords = ["quant", "alpha", "factor", "strategy", "backtest", "evolution"]
        found_keywords = []
        for keyword in keywords:
            if keyword.lower() in response.text.lower():
                found_keywords.append(keyword)
        
        if found_keywords:
            print(f"   检测到量化相关关键词: {', '.join(found_keywords)}")
        
        # 检查API端点
        api_endpoints = [
            "/_stcore/health",
            "/_stcore/stream",
            "/_stcore/allowed-message-origins"
        ]
        
        print("\n2. 测试Streamlit API端点...")
        for endpoint in api_endpoints:
            try:
                api_url = f"{url}{endpoint}"
                api_response = requests.get(api_url, timeout=5)
                print(f"   {endpoint}: HTTP {api_response.status_code}")
            except Exception as e:
                print(f"   {endpoint}: 连接失败 - {str(e)}")
        
        # 测试网站性能
        print("\n3. 测试网站性能...")
        start_time = time.time()
        try:
            perf_response = requests.get(url, timeout=10)
            load_time = time.time() - start_time
            print(f"   页面加载时间: {load_time:.2f}秒")
            
            if load_time < 2:
                print("   ✅ 加载速度良好")
            elif load_time < 5:
                print("   ⚠️ 加载速度一般")
            else:
                print("   ❌ 加载速度较慢")
                
        except Exception as e:
            print(f"   性能测试失败: {str(e)}")
        
        print("\n" + "=" * 60)
        print("测试完成！")
        
        # 生成测试报告
        test_result = {
            "url": url,
            "status_code": response.status_code,
            "is_streamlit": "You need to enable JavaScript to run this app" in response.text,
            "response_size": len(response.content),
            "keywords_found": found_keywords,
            "test_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return test_result
        
    except requests.exceptions.Timeout:
        print("❌ 连接超时 - 网站可能无法访问或响应过慢")
        return {"error": "连接超时"}
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误 - 网站可能无法访问")
        return {"error": "连接错误"}
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return {"error": str(e)}

if __name__ == "__main__":
    result = test_quantbrain_website()
    
    # 保存测试结果
    with open("quantbrain_website_test_result.txt", "w", encoding="utf-8") as f:
        f.write("QuantBrain网站测试报告\n")
        f.write("=" * 40 + "\n")
        f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"测试URL: {result.get('url', 'N/A')}\n")
        
        if "error" in result:
            f.write(f"测试结果: 失败 - {result['error']}\n")
        else:
            f.write(f"HTTP状态码: {result.get('status_code', 'N/A')}\n")
            f.write(f"是否为Streamlit应用: {result.get('is_streamlit', False)}\n")
            f.write(f"响应大小: {result.get('response_size', 0)} 字节\n")
            f.write(f"检测到的关键词: {', '.join(result.get('keywords_found', []))}\n")
            f.write("测试结果: 成功\n")
    
    print("\n测试报告已保存到: quantbrain_website_test_result.txt")