import os

def patch_template(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    if "PROJECT2" in content:
        return # already patched

    if 'ats_template' in filepath:
        old_str = r"""% ============ PROJECTS ============
\sectionheading{PROJECTS}
\textbf{<<PROJECT1_NAME>>}\\
<<PROJECT1_DESCRIPTION>>\\
\textit{Technologies:} <<PROJECT1_TECH>>\\
Link: \href{<<PROJECT1_LINK>>}{<<PROJECT1_LINK>>}"""
        new_str = r"""% %SECTION_START:PROJECTS%
% ============ PROJECTS ============
\sectionheading{PROJECTS}
\textbf{<<PROJECT1_NAME>>}\\
<<PROJECT1_DESCRIPTION>>\\
\textit{Technologies:} <<PROJECT1_TECH>>\\
Link: \href{<<PROJECT1_LINK>>}{<<PROJECT1_LINK>>}

% %SECTION_START:PROJECT2%
\vspace{6pt}
\textbf{<<PROJECT2_NAME>>}\\
<<PROJECT2_DESCRIPTION>>\\
\textit{Technologies:} <<PROJECT2_TECH>>\\
Link: \href{<<PROJECT2_LINK>>}{<<PROJECT2_LINK>>}
% %SECTION_END:PROJECT2%

% %SECTION_START:PROJECT3%
\vspace{6pt}
\textbf{<<PROJECT3_NAME>>}\\
<<PROJECT3_DESCRIPTION>>\\
\textit{Technologies:} <<PROJECT3_TECH>>\\
Link: \href{<<PROJECT3_LINK>>}{<<PROJECT3_LINK>>}
% %SECTION_END:PROJECT3%
% %SECTION_END:PROJECTS%"""
        content = content.replace(old_str, new_str)
        
    elif 'classic_template' in filepath:
        old_str = r"""%---- PROJECTS ----
\section{Projects}
\textbf{<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{View Project}\\
\textit{Technologies Used:} <<PROJECT1_TECH>>
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}"""
        new_str = r"""% %SECTION_START:PROJECTS%
%---- PROJECTS ----
\section{Projects}
\textbf{<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{View Project}\\
\textit{Technologies Used:} <<PROJECT1_TECH>>
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}

% %SECTION_START:PROJECT2%
\vspace{6pt}
\textbf{<<PROJECT2_NAME>>} \hfill \href{<<PROJECT2_LINK>>}{View Project}\\
\textit{Technologies Used:} <<PROJECT2_TECH>>
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT2_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT2%

% %SECTION_START:PROJECT3%
\vspace{6pt}
\textbf{<<PROJECT3_NAME>>} \hfill \href{<<PROJECT3_LINK>>}{View Project}\\
\textit{Technologies Used:} <<PROJECT3_TECH>>
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT3_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT3%
% %SECTION_END:PROJECTS%"""
        content = content.replace(old_str, new_str)

    elif 'modern_template' in filepath:
        old_str = r"""%---- PROJECTS ----
\section*{Projects}
\textbf{\color{primary}<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{\small View Project}\\
{\small\textit{Technologies:} <<PROJECT1_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}"""
        new_str = r"""% %SECTION_START:PROJECTS%
%---- PROJECTS ----
\section*{Projects}
\textbf{\color{primary}<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{\small View Project}\\
{\small\textit{Technologies:} <<PROJECT1_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}

% %SECTION_START:PROJECT2%
\vspace{6pt}
\textbf{\color{primary}<<PROJECT2_NAME>>} \hfill \href{<<PROJECT2_LINK>>}{\small View Project}\\
{\small\textit{Technologies:} <<PROJECT2_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT2_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT2%

% %SECTION_START:PROJECT3%
\vspace{6pt}
\textbf{\color{primary}<<PROJECT3_NAME>>} \hfill \href{<<PROJECT3_LINK>>}{\small View Project}\\
{\small\textit{Technologies:} <<PROJECT3_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT3_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT3%
% %SECTION_END:PROJECTS%"""
        content = content.replace(old_str, new_str)

    elif 'resume_template' in filepath or 'p1_template' in filepath:
        old_str = r"""% %SECTION_START:PROJECTS%
% ============ PROJECTS ============
\section{Projects}
\textbf{<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{View Project} \\
\textit{Tech Stack: <<PROJECT1_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECTS%"""
        new_str = r"""% %SECTION_START:PROJECTS%
% ============ PROJECTS ============
\section{Projects}
\textbf{<<PROJECT1_NAME>>} \hfill \href{<<PROJECT1_LINK>>}{View Project} \\
\textit{Tech Stack: <<PROJECT1_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT1_DESCRIPTION>>
\end{itemize}

% %SECTION_START:PROJECT2%
\vspace{6pt}
\textbf{<<PROJECT2_NAME>>} \hfill \href{<<PROJECT2_LINK>>}{View Project} \\
\textit{Tech Stack: <<PROJECT2_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT2_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT2%

% %SECTION_START:PROJECT3%
\vspace{6pt}
\textbf{<<PROJECT3_NAME>>} \hfill \href{<<PROJECT3_LINK>>}{View Project} \\
\textit{Tech Stack: <<PROJECT3_TECH>>}
\begin{itemize}[leftmargin=*, nosep]
    \item <<PROJECT3_DESCRIPTION>>
\end{itemize}
% %SECTION_END:PROJECT3%
% %SECTION_END:PROJECTS%"""
        content = content.replace(old_str, new_str)
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Patched {filepath}")

templates_dir = "templates"
for filename in os.listdir(templates_dir):
    if filename.endswith(".tex"):
        patch_template(os.path.join(templates_dir, filename))
