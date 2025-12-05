"""
Script pour générer le PDF d'architecture
Nécessite: pip install markdown pdfkit
Ou utilisez: pandoc docs/ARCHITECTURE.md -o docs/ARCHITECTURE.pdf
"""
import os
import subprocess
import sys

def generate_pdf():
    """Génère le PDF à partir du markdown"""
    md_file = os.path.join(os.path.dirname(__file__), '..', 'docs', 'ARCHITECTURE.md')
    pdf_file = os.path.join(os.path.dirname(__file__), '..', 'docs', 'ARCHITECTURE.pdf')
    
    # Vérifier si pandoc est installé
    try:
        subprocess.run(['pandoc', '--version'], capture_output=True, check=True)
        
        # Générer le PDF
        cmd = [
            'pandoc',
            md_file,
            '-o', pdf_file,
            '--pdf-engine=wkhtmltopdf',
            '--variable', 'geometry:margin=2cm'
        ]
        
        subprocess.run(cmd, check=True)
        print(f"PDF généré avec succès : {pdf_file}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Pandoc n'est pas installé.")
        print("Alternative : Utilisez un convertisseur en ligne ou Markdown to PDF")
        print(f"Fichier source : {md_file}")
        return False

if __name__ == '__main__':
    generate_pdf()

