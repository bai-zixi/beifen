import os
import cv2

# ================= 1. 自动读取 TFW 文件的工具函数 =================
def read_tfw_file(tfw_path):
    """
    读取并解析 .tfw 文件，返回包含核心参数的字典
    """
    if not os.path.exists(tfw_path):
        print(f"❌ 找不到 tfw 文件: {tfw_path}")
        return None
    try:
        with open(tfw_path, 'r') as file:
            lines = file.readlines()
        
        if len(lines) < 6:
            print("❌ .tfw 文件格式错误，不足 6 行数据！")
            return None
            
        A = float(lines[0].strip())
        D = float(lines[1].strip())
        B = float(lines[2].strip())
        E = float(lines[3].strip())
        C = float(lines[4].strip())
        F = float(lines[5].strip())
        
        return {'A': A, 'D': D, 'B': B, 'E': E, 'C': C, 'F': F}
    except Exception as e:
        print(f"❌ 读取 .tfw 文件时发生错误: {e}")
        return None

# ================= 2. 核心配置与坐标数据 =================
# 图片路径
image_path = r"C:\Users\PC\Desktop\2026_05_02_06_07_04\RoboCup2025-NuBot_Resuce-1m_06_10_31.tif"
# 💡 魔法操作：自动推导同名的 .tfw 文件路径
tfw_path = image_path.replace(".tif", ".tfw")

# 你识别到的目标世界坐标 (真实坐标x, 真实坐标y) 
dolls_coords = [(1.64, 0.6),(2.4,-3.2),(2.4,-1.2),(6.5,3.0),(6.6,1.8),(7.2,3.4),(8.0,2.0)]  # 玩偶
qrs_coords = [(1.2,-3.6),(3,-3.4),(3.8,2.3),(3.6,3.6),(4.8,2.4),(5.8,3.9)]    # 二维码

# ================= 3. 主程序逻辑 =================
def main():
    # 步骤 A：自动读取并提取参数
    params = read_tfw_file(tfw_path)
    if not params:
        print("程序终止：请确保 .tfw 文件与 .tif 文件在同一文件夹且同名。")
        return
        
    A = params['A']
    E = params['E']
    C = params['C']
    F = params['F']
    print(f"✅ 成功从 {os.path.basename(tfw_path)} 提取参数:")
    print(f"   分辨率(A,E): {A}, {E}")
    print(f"   原点(C,F): {C}, {F}\n")

    # 步骤 B：读取建图图片
    img = cv2.imread(image_path)
    if img is None:
        print(f"❌ 找不到图片，请检查路径！({image_path})")
        return

    # 步骤 C：定义画图函数
    def draw_points(coords, color, radius=6):
        for world_x, world_y in coords:
            # TFW 逆向转换公式 (已包含 X/Y 互换对齐 ROS 坐标系)
            pixel_x = int((world_y - C) / A)
            pixel_y = int((world_x - F) / E)
            
            # 安全判断：防止坐标超出图片范围报错
            if 0 <= pixel_x < img.shape[1] and 0 <= pixel_y < img.shape[0]:
                cv2.circle(img, (pixel_x, pixel_y), radius, color, -1)
                print(f"  -> 坐标 ({world_x:>5.2f}, {world_y:>5.2f}) 已映射到像素点 ({pixel_x}, {pixel_y})")
            else:
                print(f"  -> ⚠️ 警告: 坐标 ({world_x}, {world_y}) 超出了图片显示范围！")

    # 步骤 D：执行画图
    print("🎯 正在标注玩偶 (蓝色)...")
    draw_points(dolls_coords, (255, 0, 0), radius=50)

    print("\n🎯 正在标注二维码 (红色)...")
    draw_points(qrs_coords, (0, 0, 255), radius=50)

    # 步骤 E：保存结果
    # 将输出文件保存在原目录，加一个 _marked 后缀
    output_path = image_path.replace(".tif", "_.tif")
    cv2.imwrite(output_path, img)
    print(f"\n🎉 画图完成！已自动获取底层坐标并生成最终地图:\n   {output_path}")

if __name__ == "__main__":
    main()