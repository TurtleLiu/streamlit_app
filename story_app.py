import streamlit as st
import openai
import base64
import os
import tempfile
from PIL import Image
import io
import json
import requests

# 设置页面配置
st.set_page_config(
    page_title="✨ 魔法故事工厂",
    page_icon="🧚‍♀️",
    layout="wide"
)

# 添加自定义CSS样式
st.markdown("""
<style>
    /* 主标题样式 */
    .main-title {
        color: #FF6B8B;
        font-size: 2.5rem;
        text-align: center;
        margin-bottom: 0.5rem;
        font-weight: bold;
    }
    
    /* 副标题样式 */
    .sub-title {
        color: #6A5ACD;
        text-align: center;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }
    
    /* 侧边栏样式 */
    .sidebar-header {
        color: #FF6B8B;
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    
    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(135deg, #FF6B8B 0%, #FF8E53 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 8px 20px;
        font-weight: bold;
        font-size: 1rem;
        transition: all 0.3s ease;
        width: 100%;
        margin-bottom: 8px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
    }
    
    /* 重置按钮样式 */
    .reset-button > button {
        background: linear-gradient(135deg, #6A5ACD 0%, #9370DB 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 8px 20px;
        font-weight: bold;
        font-size: 1rem;
        transition: all 0.3s ease;
        width: 100%;
        margin-top: 5px;
    }
    
    .reset-button > button:hover {
        transform: translateY(-2px);
    }
    
    /* 音频播放器样式 */
    audio {
        width: 100%;
        margin: 10px 0;
    }
    
    /* 故事文本区域样式 */
    .story-text {
        background: #f8f9fa;
        padding: 15px;
        height: 300px;
        overflow-y: auto;
        font-family: 'Arial', 'Microsoft YaHei', sans-serif;
        line-height: 1.6;
        color: #333;
        font-size: 14px;
        margin-top: 10px;
        border: 1px solid #e0e0e0;
    }
    
    /* 调整metric组件的样式 */
    div[data-testid="stMetric"] {
        background-color: #f8f9fa;
        padding: 10px 5px;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        color: #666;
    }
    
    div[data-testid="stMetricValue"] {
        font-size: 1.2rem;
        color: #FF6B8B;
        font-weight: bold;
    }
    
    /* 上传区域样式 */
    .upload-hint {
        text-align: center;
        color: #666;
        font-size: 0.9rem;
        margin-top: 10px;
    }
    
    /* 小字号文本 */
    .small-text {
        font-size: 0.85rem;
        color: #666;
    }
    
    /* 调整标题字号 */
    h3 {
        font-size: 1.2rem !important;
        margin-bottom: 10px !important;
    }
    
    h4 {
        font-size: 1rem !important;
        margin-bottom: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# 初始化OpenAI客户端
def init_openai_client():
    """初始化OpenAI客户端"""
    return openai.OpenAI(
        api_key="sk-bGelDOkVt64HBKNhMtgxI3v2Au04hsjohTykYSWUef0mape9",
        base_url="https://4.0.wokaai.com/v1/",
    )

# 将图片转换为base64
def image_to_base64(image):
    """将PIL Image转换为base64字符串"""
    buffered = io.BytesIO()
    # 根据图片格式保存
    if image.mode == 'RGBA':
        image = image.convert('RGB')
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# 生成故事 - 使用API服务
def generate_story_api(image_base64, style, language, max_words, client, model_name):
    """调用API服务生成故事"""
    
    # 修复语言判断逻辑
    actual_language = "中文" if language == "中文 🇨🇳" else "英文"
    
    # 根据实际语言设置提示词
    if actual_language == "中文":
        word_limit = f"请生成大约{max_words}字的故事。"
        if style == "童话风格 🧚‍♀️":
            prompt = f"请根据这张图片创作一个有趣、温馨的童话故事，适合儿童阅读。故事要有想象力，包含魔法或奇幻元素。{word_limit}仅输出生成的故事文字，不要有其他内容。"
        elif style == "科幻风格 🚀":
            prompt = f"请根据这张图片创作一个科幻故事，包含未来科技、外星文明或时空旅行等元素。{word_limit}仅输出生成的故事文字，不要有其他内容。"
        else:  # 写实风格
            prompt = f"请根据这张图片创作一个真实感人的故事，描述图片中的场景和可能发生的故事。{word_limit}仅输出生成的故事文字，不要有其他内容。"
    else:  # 英文
        word_limit = f"Please generate a story of approximately {max_words} words."
        if style == "童话风格 🧚‍♀️":
            prompt = f"Please create a fun, heartwarming fairy tale based on this image, suitable for children. The story should be imaginative and include magical or fantasy elements. {word_limit} Only output the generated story text, no other content."
        elif style == "科幻风格 🚀":
            prompt = f"Please create a science fiction story based on this image, including elements like future technology, alien civilizations, or time travel. {word_limit} Only output the generated story text, no other content."
        else:  # 写实风格
            prompt = f"Please create a realistic and touching story based on this image, describing the scene and the possible story behind it. {word_limit} Only output the generated story text, no other content."
    
    try:
        # 根据字数设置max_tokens
        if actual_language == "中文":
            max_tokens = int(max_words * 1.5)
        else:
            max_tokens = int(max_words * 1.2)
        
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=min(max_tokens, 1000),
            temperature=0.8
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"生成故事时出错: {str(e)}")
        return None

# 调用本地Ollama模型生成故事描述
def generate_story_ollama(image_base64, model_name, style, language, max_words):
    """调用本地Ollama模型生成故事"""
    
    # 设置Ollama API端点
    OLLAMA_API_URL = "http://localhost:11434/api/generate"
    
    # 根据语言和风格构建提示词
    actual_language = "中文" if language == "中文 🇨🇳" else "英文"
    
    if actual_language == "中文":
        if style == "童话风格 🧚‍♀️":
            prompt = f"请根据这张图片创作一个有趣、温馨的中文童话故事，适合儿童阅读。故事要有想象力，包含魔法或奇幻元素。请生成大约{max_words}字的故事。"
        elif style == "科幻风格 🚀":
            prompt = f"请根据这张图片创作一个中文科幻故事，包含未来科技、外星文明或时空旅行等元素。请生成大约{max_words}字的故事。"
        else:  # 写实风格
            prompt = f"请根据这张图片创作一个真实感人的中文故事，描述图片中的场景和可能发生的故事。请生成大约{max_words}字的故事。"
    else:  # 英文
        if style == "童话风格 🧚‍♀️":
            prompt = f"Please create a fun, heartwarming fairy tale based on this image, suitable for children. The story should be imaginative and include magical or fantasy elements. Please generate a story of approximately {max_words} words."
        elif style == "科幻风格 🚀":
            prompt = f"Please create a science fiction story based on this image, including elements like future technology, alien civilizations, or time travel. Please generate a story of approximately {max_words} words."
        else:  # 写实风格
            prompt = f"Please create a realistic and touching story based on this image, describing the scene and the possible story behind it. Please generate a story of approximately {max_words} words."
    
    try:
        # 构建请求数据
        request_data = {
            "model": model_name,
            "prompt": prompt,
            "images": [image_base64],
            "stream": False,
        }
        
        # 发送请求到Ollama API
        response = requests.post(OLLAMA_API_URL, json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "").strip()
        else:
            st.error(f"Ollama API请求失败: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.error("无法连接到Ollama服务。请确保Ollama已启动并在本地运行。")
        return None
    except Exception as e:
        st.error(f"调用Ollama模型时出错: {str(e)}")
        return None

# 生成语音 - 使用OpenAI TTS API
def generate_audio(text, voice_name, filename="story_audio.mp3"):
    """使用OpenAI TTS API生成语音文件"""
    try:
        # 初始化OpenAI客户端
        client = init_openai_client()
        
        # 创建临时文件路径
        temp_file = os.path.join(tempfile.gettempdir(), filename)
        
        # 使用流式响应方式创建语音
        with client.audio.speech.with_streaming_response.create(
            model="tts-1",
            input=text,
            voice=voice_name,  # 使用传入的声音名称
            response_format="mp3",  # 指定输出格式
            speed=1.0  # 语速（0.25-4.0）
        ) as response:
            # 确保目录存在
            os.makedirs(os.path.dirname(temp_file) or ".", exist_ok=True)
            # 流式写入文件
            response.stream_to_file(temp_file)
        
        return temp_file
        
    except Exception as e:
        st.error(f"生成语音时出错: {str(e)}")
        return None

# 测试API服务连接
def test_api_service(client, model_name):
    """测试API服务是否正常"""
    try:
        # 发送一个简单的测试请求
        client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "user", "content": "Hello, test message."}
            ],
            max_tokens=10
        )
        return True
    except Exception as e:
        st.error(f"API服务测试失败: {str(e)}")
        return False

# 测试Ollama服务连接
def test_ollama_service(model_name):
    """测试Ollama服务是否正常"""
    try:
        OLLAMA_API_URL = "http://localhost:11434/api/generate"
        request_data = {
            "model": model_name,
            "prompt": "Hello, test message.",
            "stream": False,
        }
        response = requests.post(OLLAMA_API_URL, json=request_data, timeout=100)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        st.error("无法连接到Ollama服务。请确保Ollama已启动并在本地运行。")
        return False
    except Exception as e:
        st.error(f"Ollama服务测试失败: {str(e)}")
        return False

# 声音选择映射（英文名 -> 中文描述）
VOICE_OPTIONS = {
    "fable": "生动活泼",
    "alloy": "中性清晰",
    "echo": "温暖饱满", 
    "onyx": "深沉稳重",
    "nova": "明亮活力",
    "shimmer": "柔和悦耳"
}

# 主应用
def main():
    # 使用自定义样式显示标题
    st.markdown('<h1 class="main-title">✨ 魔法故事工厂</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">上传图片，选择风格，让魔法为你创作专属故事！</p>', unsafe_allow_html=True)
    

    # 初始化session state
    if 'story' not in st.session_state:
        st.session_state.story = None
    if 'audio_file' not in st.session_state:
        st.session_state.audio_file = None
    if 'image' not in st.session_state:
        st.session_state.image = None
    if 'generating' not in st.session_state:
        st.session_state.generating = False
    if 'show_results' not in st.session_state:
        st.session_state.show_results = False
    if 'test_result' not in st.session_state:
        st.session_state.test_result = None
    
    # 创建左边栏（设置区域）
    with st.sidebar:
        # 模型设置部分
        st.markdown('<div class="sidebar-header">⚙️ 模型设置</div>', unsafe_allow_html=True)
        
        # 调用方式选择
        call_method = st.radio(
            "调用方式",
            ["API服务", "本地模型"],
            key="call_method",
            index=0  # 默认选择API服务
        )
        
        # 模型选择 - 根据调用方式动态显示
        if call_method == "API服务":
            model_options = ["gpt-4.1", "deepseek-v3"]
            default_model = "gpt-4.1"
        else:  # 本地模型
            model_options = ["llava", "gemma3"]
            default_model = "llava"
        
        model_name = st.selectbox(
            "选择模型",
            model_options,
            key="model_name",
            index=model_options.index(default_model)
        )
        
        if st.button("测试模型连接状态", key="test_button", use_container_width=True):
            if call_method == "API服务":
                client = init_openai_client()
                if test_api_service(client, model_name):
                    st.success("✅ API服务连接正常！")
                    st.session_state.test_result = "success"
                else:
                    st.error("❌ API服务连接失败！")
                    st.session_state.test_result = "error"
            else:
                if test_ollama_service(model_name):
                    st.success("✅ 本地模型连接正常！")
                    st.session_state.test_result = "success"
                else:
                    st.error("❌ 本地模型连接失败！")
                    st.session_state.test_result = "error"
        
        # 故事设置部分
        st.markdown('<div class="sidebar-header">🎨 故事设置</div>', unsafe_allow_html=True)
        
        # 故事风格选择
        story_style = st.selectbox(
            "故事风格",
            ["童话风格 🧚‍♀️", "科幻风格 🚀", "写实风格 📝"],
            key="story_style"
        )
        
        # 语言选择
        language = st.radio(
            "语言选择",
            ["中文 🇨🇳", "英文 🇺🇸"],
            key="language"
        )
        
        # 字数选择
        max_words = st.slider(
            "故事长度（字数）",
            min_value=100,
            max_value=800,
            value=300,
            step=50,
            key="max_words"
        )
        
        # 声音选择
        st.markdown("### 🎵 朗读设置")
        
        # 创建声音选择下拉框
        voice_display_names = list(VOICE_OPTIONS.values())
        voice_codes = list(VOICE_OPTIONS.keys())
        
        # 使用selectbox显示中文描述，但存储英文代码
        selected_voice_display = st.selectbox(
            "朗读音色",
            voice_display_names,
            index=0,  # 默认选择第一个
            help="选择故事朗读的声音风格"
        )
        
        # 找到对应的英文代码
        selected_voice_code = voice_codes[voice_display_names.index(selected_voice_display)]
        
        # 语速调节滑块
        speech_speed = st.slider(
            "语速",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.1,
            help="调节语音播放的速度"
        )
    
    # 主页面布局 - 分为左右两列
    col1, col2 = st.columns([1, 1], gap="large")
    
    # 左侧列 - 图片上传和显示
    with col1:
        # 添加并排的开始生成和重置按钮
        button_col1, button_col2 = st.columns([2, 8], gap="small")
        with button_col1:
            generate_button = st.button(
                "🚀 开始生成",
                type="primary",
                key="generate_button",
            )
        with button_col2:
            reset_button = st.button(
                "🔄 重置",
                key="reset_button",
            )
        # 当点击重置按钮时
        if reset_button:
            st.session_state.story = None
            st.session_state.audio_file = None
            st.session_state.show_results = False
            st.session_state.test_result = None
            st.rerun()

        st.markdown("#### 📸 上传图片")
        
        # 文件上传器
        uploaded_file = st.file_uploader(
            "选择图片文件",
            type=['jpg', 'jpeg', 'png', 'webp'],
            key="image_uploader",
            label_visibility="collapsed"
        )
        
        if uploaded_file is not None:
            try:
                # 打开并显示图片
                image = Image.open(uploaded_file)
                st.session_state.image = image
                
                # 调整图片大小以适应显示
                max_size = (450, 450)
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # 显示图片
                st.image(image, width=420)
                
            except Exception as e:
                st.error(f"无法读取图片: {str(e)}")
        else:
            # 显示上传提示
            st.markdown('<div class="upload-hint">', unsafe_allow_html=True)
            st.markdown("请上传图片开始创作")
            st.markdown('<p class="small-text">支持格式: JPG, PNG, WebP</p>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # 右侧列 - 结果展示
    with col2:
        # 当点击生成按钮时
        if generate_button:
            if st.session_state.image is None:
                st.warning("请先上传图片！")
            else:
                st.session_state.generating = True
                st.session_state.show_results = False
                st.session_state.story = None
                st.session_state.audio_file = None
                
                # 显示生成状态
                with st.spinner("正在生成故事..."):
                    try:
                        # 转换图片为base64
                        image_base64 = image_to_base64(st.session_state.image)
                        
                        # 根据选择的调用方式生成故事
                        if call_method == "API服务":
                            client = init_openai_client()
                            story = generate_story_api(
                                image_base64, 
                                story_style, 
                                language, 
                                max_words, 
                                client, 
                                model_name
                            )
                        else:  # 本地模型
                            story = generate_story_ollama(
                                image_base64, 
                                model_name, 
                                story_style, 
                                language, 
                                max_words
                            )
                        
                        if story:
                            st.session_state.story = story
                            
                            # 生成语音（使用OpenAI TTS API）
                            with st.spinner("正在生成语音..."):
                                audio_file = generate_audio(story, selected_voice_code)
                                st.session_state.audio_file = audio_file
                            
                            # 完成生成
                            st.session_state.generating = False
                            st.session_state.show_results = True
                            
                            # 重新渲染页面以显示结果
                            st.rerun()
                            
                    except Exception as e:
                        st.error(f"生成过程中出错: {str(e)}")
                        st.session_state.generating = False
        
        # 显示生成结果的区域
        if st.session_state.show_results and st.session_state.story:
            st.markdown("#### 📖 故事生成完成")
            
            # 1. 首先显示统计信息（字数等属性）- 使用st.metric
            # 获取实际语言
            actual_language = "中文" if language == "中文 🇨🇳" else "英文"
            
            # 计算字数
            if actual_language == "中文":
                word_count = len(st.session_state.story)
                word_unit = "字"
            else:
                word_count = len(st.session_state.story.split())
                word_unit = "词"
            
            # 简化风格显示（移除emoji图标）
            if "童话" in story_style:
                display_style = "童话"
            elif "科幻" in story_style:
                display_style = "科幻"
            else:
                display_style = "写实"
            
            # 简化语言显示
            if actual_language == "中文":
                display_language = "中文"
            else:
                display_language = "英文"
            
            # 显示声音信息
            display_voice = VOICE_OPTIONS[selected_voice_code].split(" - ")[0]
            
            # 显示模型信息
            display_model = model_name
            
            # 使用st.columns和st.metric显示统计信息
            col_stats1, col_stats2, col_stats3, col_stats4 = st.columns(4)
            with col_stats1:
                st.metric("语言", display_language)
            with col_stats2:
                st.metric("字数", f"{word_count} {word_unit}")
            with col_stats3:
                st.metric("风格", display_style)
            with col_stats4:
                st.metric("朗读音色", display_voice)
            
            # 2. 然后显示音频播放栏
            st.markdown("#### 🎵 听故事")
            if st.session_state.audio_file:
                try:
                    with open(st.session_state.audio_file, 'rb') as f:
                        audio_bytes = f.read()
                    
                    # 播放音频控件
                    st.audio(audio_bytes, format='audio/mp3')
                    
                except Exception as e:
                    st.error(f"音频播放出错: {str(e)}")
            
            # 3. 最后显示具体故事内容
            st.markdown("#### 📜 故事内容")
            # 创建文本显示区域
            story_html = f"""
            <div class="story-text">
            {st.session_state.story}
            </div>
            """
            st.markdown(story_html, unsafe_allow_html=True)
        
        # 如果正在生成，显示等待信息
        elif st.session_state.generating:
            st.info("正在生成故事和音频，请稍候...")
            
            # 简单的进度显示
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**分析图片**")
                st.progress(30)
            with col2:
                st.markdown("**创作故事**")
                st.progress(50)
            with col3:
                st.markdown("**制作音频**")
                st.progress(20)
        
        # 初始状态显示
        elif not st.session_state.show_results and not st.session_state.generating:
            st.markdown("#### 🎪 欢迎使用")
            
            # 简单的步骤说明
            st.markdown('<p class="small-text">使用步骤:</p>', unsafe_allow_html=True)
            
            steps_col1, steps_col2, steps_col3 = st.columns(3)
            with steps_col1:
                st.markdown("1️⃣")
                st.markdown("上传图片")
            with steps_col2:
                st.markdown("2️⃣")
                st.markdown("设置参数")
            with steps_col3:
                st.markdown("3️⃣")
                st.markdown("开始生成")

if __name__ == "__main__":
    main()