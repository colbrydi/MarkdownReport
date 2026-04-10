
"""
MarkdownReport.py

Utilities for building lightweight Markdown-based reports from within
Jupyter notebooks. Supports text, figures, and pandas DataFrames,
with optional export to Markdown, HTML, and PDF.
"""

from pathlib import Path

import markdown
import matplotlib
import matplotlib.pylab as plt
import pandas as pd
from IPython.display import Markdown, display


#TODO: Add css component similar to data
def incert_tags(thistring, data_tags):
    for tag in data_tags:
        tagstr = f"[[{tag}]]"
        if tagstr in thistring:
            thistring=thistring.replace(tagstr,f"{data_tags[tag]}")
    return thistring
    
def md(data, directory=None, echo=True):
    """
    Converts a list of markdown strings into a single markdown string.

    Parameters:
    data (list): List of markdown strings.
    directory (str): Directory path to be removed from image paths in the markdown strings.

    Returns:
    str: Combined markdown string.
    """
    markdown = ""
    for cell in data:
        if directory:
            cell = cell.replace(f"({directory}/", '(')
        markdown += cell
    return markdown

#CSS notes from https://dev.to/dcodeyt/creating-beautiful-html-tables-with-css-428l
def html(data, directory=None):
    """
    Converts a list of markdown strings into a single HTML string.

    Parameters:
    data (list): List of markdown strings.
    directory (str): Directory path to be adjusted in image paths in the markdown strings.

    Returns:
    str: Combined HTML string.
    """
    html = """<!DOCTYPE html>
    <html lang="en">
    
    <head>
        <meta charset="utf-8">
        <style type="text/css">

        table, th, td {
            margin: 6px 0;
            font-size: 0.9em;
            font-family: sans-serif;
            box-shadow: 0 0 20px rgba(0, 0, 0, 0.15);
        }

        thead tr {
            background-color: #184553;
            color: #ffffff;
            text-align: left;
        }
        

        th, td {
            padding: 4px 5px;
        }


        tbody tr {
            border-bottom: 1px solid #dddddd;
        }
        
        tbody tr:nth-of-type(even) {
            background-color: #f3f3f3;
        }
        
        tbody tr:last-of-type {
            border-bottom: 2px solid #009879;
        }


        </style>
    </head>

    <body>
    """
    
    for cell in data:
        if directory:
            cell = cell.replace(f"({directory}/", '(./')
        html += markdown.markdown(cell, extensions=['markdown.extensions.tables'])

    html += """</body>
    </html>
    """
    return html

class report():
    """
    A class to create and manage a markdown report in a Jupyter notebook.

    Attributes:
    directory (str): The directory where the report files will be stored.
    filename (str): The name of the markdown file.
    figcount (int): Counter for the figures added to the report.
    data (list): List to store the markdown content.
    """

    def __init__(self, directory='report', filename=None,echo=True):
        """
        Initializes the report class with a specified directory and filename.

        Parameters:
        directory (str): The directory where the report files will be stored. Default is 'report'.
        filename (str): The name of the markdown file. Default is 'markdown.md'.
        """


        self.directory = Path(f"{directory}")
        self.directory.mkdir(parents=True, exist_ok=True)
        
        if filename is None:
            filename = f"{self.directory.with_suffix(".pdf")}"

        self.filename = self.directory / filename
        self.figcount = 0
        if not echo:
            self.current_backend = matplotlib.get_backend()
            matplotlib.use('Agg')
            plt.ioff()
        self.echo = echo;
        self.data = []

    def write(self, myinput=None, tag_dict=None):
        """
        Writes input to the markdown report and displays it in the Jupyter notebook.

        Parameters:
        myinput (str, plt.Figure, or pd.DataFrame): The input to be written to the markdown report. Can be a string, a matplotlib figure, or a pandas DataFrame.
        """
        if myinput is None:
            myinput = plt.gcf()
        if isinstance(myinput, str):
            if tag_dict:
                myinput = incert_tags(myinput,tag_dict)
            self.data.append(f"{myinput}  \n")
            if self.echo:
                display(Markdown('\n<font color="red">\n\n'+myinput+'\n</font>\n'))
        elif isinstance(myinput, plt.Figure):
            filename = f"figure_{self.figcount}.png"
            figfile = self.directory / filename
            
            plt.tight_layout()
            #plt.subplots_adjust(left=0.3, right=0.9, bottom=0.3, top=0.9)

            myinput.savefig(figfile, dpi=300, bbox_inches = "tight")
            self.figcount += 1
            if len(myinput.axes) > 0:
                title = myinput.axes[0].get_title()
            else:
                title=''
            #self.data.append(f"## {title}  \n")
            self.data.append(f"![{title}]({figfile})\n")
            if self.echo:
                myinput.axes[0].set_facecolor('lightcoral')
                plt.show()
            plt.close(myinput)
        elif isinstance(myinput, pd.DataFrame):
            tablemd = myinput.to_markdown()
            self.data.append(f"{tablemd}  \n")
            if self.echo:
                display(Markdown('<font color="red">\n\n'+tablemd+'\n</font>\n'))
        else:
            if self.echo:
                display(Markdown('<font color="red">\n\n'+type(myinput)+'\n</font>\n'))

    def show(self):
        """
        Displays the content of the report in the Jupyter notebook.
        """
        html_content = ""
        for cell in self.data:
            html_content += markdown.markdown(cell, extensions=['markdown.extensions.tables'])
        if self.echo:
            display(Markdown(html_content))

    def md_out(self, filename=None):
        """
        Outputs the markdown report to a file.

        Parameters:
        filename (str): The name of the output markdown file. If None, the default filename is used.
        """
        if filename is None:
            filename = self.filename.with_suffix(".md")

        with open(filename, "w") as fid:
            fid.write(md(self.data, str(self.directory)))

    def html_out(self, filename=None):
        """
        Outputs the HTML version of the report to a file.

        Parameters:
        filename (str): The name of the output HTML file. If None, the default filename with a .html extension is used.
        """
        if filename is None:
            filename = self.filename.with_suffix(".html")

        with open(filename, "w") as fid:
            fid.write(html(self.data, str(self.directory)))

    def pdf_out(self, filename=None):
        """
        Converts the markdown report to a PDF file.

        Parameters:
        filename (str): The name of the output PDF file. If None, the default filename with a .pdf extension is used.
        """
        from xhtml2pdf import pisa

        if filename is None:
            filename = f"{self.filename.with_suffix(".pdf")}"
        

        with open(filename, "w+b") as result_FID:
            pisa_status = pisa.CreatePDF(html(self.data), dest=result_FID)


            