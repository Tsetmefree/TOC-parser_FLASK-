
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import re
import json
from pathlib import Path
import tempfile
from typing import List, Dict

from docx import Document
import pdfplumber

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'pdf', 'docx'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


# TOCParser 类 
class TOCParser:
    
    def __init__(self, file_path: str, page_offset: int = 0):
        self.file_path = Path(file_path)
        self.suffix = self.file_path.suffix.lower()
        self.page_offset = page_offset
        self.toc_entries = []
        
    def parse(self) -> Dict:
        """主解析函数"""
        print(f"📖 开始解析: {self.file_path.name}")
        
        try:
            # 读取文档
            if self.suffix == '.docx':
                paragraphs = self._read_docx()
            elif self.suffix == '.pdf':
                paragraphs = self._read_pdf()
            else:
                return self._error_result(f"不支持的格式: {self.suffix}")
            
            # 提取目录
            self._extract_toc(paragraphs)
            
            # 构建结构
            structured = self._build_tree()
            
            return self._generate_result(structured)
        
        except Exception as e:
            print(f"❌ 错误: {e}")
            import traceback
            traceback.print_exc()
            return self._error_result(str(e))
    
    def _read_docx(self) -> List[str]:
        """读取DOCX"""
        print("  → 读取DOCX...")
        doc = Document(self.file_path)
        paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        print(f"  ✓ {len(paras)} 个段落")
        return paras
    
    def _read_pdf(self) -> List[str]:
        """读取PDF"""
        print("  → 读取PDF...")
        lines = []
        with pdfplumber.open(self.file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    lines.extend([ln.strip() for ln in text.split('\n') if ln.strip()])
        print(f"  ✓ {len(lines)} 行文本")
        return lines
    
    def _extract_toc(self, paragraphs: List[str]):
        """提取目录条目"""
        print("  → 提取目录...")
        
        patterns = [
            (r'^(\d+)\.\s+(.+?)\.{2,}(\d+)$', 'dot-fill'),
            (r'^(\d+\.\d+)\s+(.+?)\.{2,}(\d+)$', 'dot-fill'),
            (r'^(\d+\.\d+\.\d+)\s+(.+?)\.{2,}(\d+)$', 'dot-fill'),
            (r'^(\d+)\.\s+([^\t]+?)\t+(\d+)$', 'tab'),
            (r'^(\d+\.\d+)\s+([^\t]+?)\t+(\d+)$', 'tab'),
            (r'^(\d+)\.\s+(.+?)\s{3,}(\d+)$', 'space'),
            (r'^(\d+\.\d+)\s+(.+?)\s{3,}(\d+)$', 'space'),
        ]
        
        in_toc = False
        match_count = 0
        
        for text in paragraphs:
            if re.search(r'^目\s*录$', text):
                in_toc = True
                print("  ✓ 找到目录")
                continue
            
            if not in_toc:
                continue
            
            if text.startswith(('附图', '附件', '附表', '第一章', '1 ')):
                if not text.startswith('1.'):
                    print("  ✓ 目录结束")
                    break
            
            for pattern, ptype in patterns:
                match = re.match(pattern, text)
                if match:
                    number = match.group(1).rstrip('.')
                    title = match.group(2).strip()
                    page = match.group(3)
                    
                    title = re.sub(r'\s+', ' ', title)
                    title = re.sub(r'\.+$', '', title)
                    
                    actual_page = int(page) + self.page_offset
                    level = number.count('.') + 1
                    
                    self.toc_entries.append({
                        'number': number,
                        'title': title,
                        'page': actual_page,
                        'level': level
                    })
                    
                    match_count += 1
                    if match_count <= 5:
                        offset_info = f" → p.{actual_page}" if self.page_offset != 0 else ""
                        print(f"     ✓ {number} {title} (第{page}页{offset_info}) [{ptype}]")
                    
                    break
        
        print(f"  ✓ 提取 {len(self.toc_entries)} 个条目")
        if len(self.toc_entries) > 5:
            print(f"     ... 还有 {len(self.toc_entries) - 5} 个")
    
    def _build_tree(self) -> List[Dict]:
        """构建树形结构"""
        print("  → 构建树形结构...")
        
        if not self.toc_entries:
            return []
        
        root = []
        stack = []
        
        for entry in self.toc_entries:
            node = {
                'number': entry['number'],
                'title': entry['title'],
                'page': entry['page'],
                'level': entry['level'],
                'children': []
            }
            
            level = entry['level']
            
            if level == 1:
                root.append(node)
                stack = [node]
            elif level == 2 and len(stack) >= 1:
                stack[0]['children'].append(node)
                stack = stack[:1] + [node]
            elif level == 3 and len(stack) >= 2:
                stack[1]['children'].append(node)
                stack = stack[:2] + [node]
        
        level_counts = {}
        for e in self.toc_entries:
            level_counts[e['level']] = level_counts.get(e['level'], 0) + 1
        
        print(f"  ✓ {len(root)} 个一级章节 (共{len(self.toc_entries)}个)")
        
        return root
    
    def _generate_result(self, structured: List[Dict]) -> Dict:
        """生成结果"""
        level_stats = {}
        for e in self.toc_entries:
            level_stats[e['level']] = level_stats.get(e['level'], 0) + 1
        
        return {
            'success': True,
            'metadata': {
                'filename': self.file_path.name,
                'format': self.suffix,
                'total_sections': len(self.toc_entries),
                'level_stats': level_stats
            },
            'toc': structured,
            'flat_list': self.toc_entries
        }
    
    def _error_result(self, msg: str) -> Dict:
        """错误结果"""
        print(f"❌ {msg}")
        return {
            'success': False,
            'error': msg,
            'metadata': {},
            'toc': [],
            'flat_list': []
        }


# ============ Flask 路由 ============
def allowed_file(filename):
    """检查文件类型"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """主页"""
    return send_from_directory('.', 'index.html')


@app.route('/api/parse', methods=['POST'])
def parse_document():
    """解析文档 API"""
    
    try:
        # 检查文件
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '未上传文件'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': '文件名为空'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': '不支持的文件格式，仅支持 .docx 和 .pdf'}), 400
        
        # 获取页码偏移参数
        page_offset = int(request.form.get('page_offset', 0))
        
        # 保存临时文件
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        print(f"\n📤 收到文件: {filename}, 偏移: {page_offset}")
        
        # 解析文档
        parser = TOCParser(filepath, page_offset=page_offset)
        result = parser.parse()
        
        # 删除临时文件
        try:
            os.remove(filepath)
            print(f"🗑️  临时文件已清理")
        except Exception as e:
            print(f"⚠️  清理临时文件失败: {e}")
        
        print(f"✅ 解析完成\n")
        return jsonify(result)
    
    except Exception as e:
        print(f"❌ 处理请求出错: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({'status': 'ok', 'message': 'TOC Parser API is running'})


if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════╗
    ║        文档目录解析器 - 服务已启动       ║
    ╠════════════════════════════════════════╣
    ║  地址: http://localhost:5000           ║
    ║  测试: http://localhost:5000/api/health║
    ╚════════════════════════════════════════╝
    """)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )