# Course Material Processor 📚

**A powerful, autonomous Agent skill for automatically processing, solving, and typesetting academic course materials.**  
**一款强大的自动化 Agent 技能，用于全自动解析、解答和排版学术课程资料。**

---

## 📖 Introduction (介绍)

**[English]**  
`course-material-processor` is a specialized Agent Skill designed to act as a "Master Controller" for processing raw academic course materials (e.g., PDF assignments, lectures, or tutorials). 

It automatically scans directories, dispatches highly-configured Subagents to generate **extremely detailed, step-by-step solutions** (with LaTeX), intelligently crops problem images from original PDFs using a bundled Python CLI, merges the outputs into a master Markdown document, and finally compiles a flawlessly styled, print-ready PDF using headless Microsoft Edge (guaranteeing perfect CJK font and MathJax support).

**[中文]**  
`course-material-processor` 是一项专用的 Agent 技能，它就像一个“总控台”，能够处理原始的学术课程资料（例如包含各种作业、课件、教程的 PDF 文件夹）。

它可以自动扫描目录，向拥有极高配置权重的子代理（Subagent）分发任务，强制生成**极为详尽、逐步推导的中文解析**（附带标准的 LaTeX 公式）。同时，它会调用底层附带的 Python CLI 工具从原版 PDF 中智能精准裁切题目配图，最后将所有结果汇编合并，并利用无头 Edge 浏览器在后台为您渲染、导出一份完美排版、毫无乱码且可以直接打印的最终版 PDF 讲义。

---

## ⚡ Features (核心特性)

*   **🤖 Subagent Delegation (多并发子代理协作)**: Automatically spawns multiple subagents to process heavy PDFs in parallel without skipping intermediate logical steps. (多路并发处理繁重的课件，并强制保证详尽的推理过程不被跳过)
*   **✂️ Smart Cropping (智能图像提取)**: Uses PyMuPDF (`fitz`) to intelligently scan and crop individual mathematical/physics problems based on standard numbering formats. (基于底层坐标系的高精度 PDF 题目配图智能裁切)
*   **🖨️ Flawless PDF Export (完美级 PDF 输出)**: Converts complex Markdown containing tables, code, and LaTeX into HTML, injecting CJK (Microsoft YaHei) fonts and MathJax engines, then prints to PDF via headless browser—say goodbye to encoding errors. (彻底解决 Markdown 转 PDF 时的中文乱码和公式渲染丢失问题)
*   **🛑 Strict Error Handling (严苛的熔断机制)**: If problem numbering is highly irregular or unparseable, the skill immediately halts and surfaces the error to the human user, ensuring 100% accuracy rather than silent failure. (一旦遭遇极不规范的排版，立刻中止并弹窗警告，绝不盲目瞎干)

---

## 🛠️ Installation (安装指南)

1. Clone or download this repository. (克隆或下载此代码仓库)
2. Place the entire `course-material-processor` folder into your local Agent plugins directory: (将整个文件夹放置到本地插件目录下：)
   `~/.gemini/config/plugins/` (For Windows: `C:\Users\<YourUsername>\.gemini\config\plugins\`)
3. Ensure you have the required Python dependencies installed: (确保已安装必要的 Python 依赖：)
   ```bash
   pip install pymupdf markdown
   ```
4. Restart your Agent interface. The skill is now installed! (重启 Agent 界面，技能即可生效！)

---

## 🚀 Usage (如何使用)

In any new conversation, simply invoke the skill with a natural language prompt like:
在任何对话框中，只需用自然语言向 Agent 下达类似如下的指令即可触发：

> "帮我调用 `course-material-processor` 这个技能，处理 `d:\桌面\流体\期末总复习` 这个文件夹里的所有课件和作业，并输出最终的 PDF 讲义。"
> *(Please run the `course-material-processor` skill on the directory `d:\桌面\流体\期末总复习` and output the final PDF document.)*

The Agent will read the `SKILL.md` instructions and orchestrate the entire workflow autonomously.
(随后 Agent 会自动读取核心指令，自主完成所有繁杂的工作流。)

---

## 📂 File Structure (文件结构)

```text
course-material-processor/
├── plugin.json                 # Plugin metadata (插件配置文件)
├── README.md                   # This file (说明文档)
└── skills/
    └── course-material-processor/
        ├── SKILL.md            # The core LLM prompt & master rules (给 Agent 看的最高控制指令)
        └── scripts/
            └── course_cli.py   # Helper script for cropping, merging, and PDF rendering (底层的裁切与排版代码)
```
