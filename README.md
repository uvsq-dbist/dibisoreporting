# Fork info

Copie de la bibliothèque [dibisoreporting](https://github.com/dibiso-upsaclay/dibisoreporting) pour adaptation locale.

branche main -> traque le repo d'origine (DiBISO/Université Paris-Saclay)  
branche dbist -> modifications effectuées par l'équipe de la DBIST/UVSQ.

## Changements

1. Format des figures produites : passage de .tex à .html et de .pdf à .png
2. Ajout de quelques lignes pour faciliter le debugging à partir d'un notebook => commented-out par défaut
3. Encodage utf-8 explicite lorsque nécessaire
4. Pour des raisons d'environnement de travail local (= Windows sans accès au sous-système Linux), les versions des bibliothèques plotly et kaleido ont dû être modifiées à la fois pour *dibisoplot* et *dibisoreporting*. La configuration suivante fonctionne sans dommage apparent : 
- plotly 6.3.1
- kaleido 1.2.0 
- openalex-analysis 0.15.2, malgré une erreur de compatibilité avec cette version de kaleido, sans conséquence notable.  
Les fichiers requirements.txt et pyproject.toml ont été mis à jour en conséquence.

## TO DO

- [ ] déLaTeXiser = supprimer les références à LaTeX dans les fonctions type fallback
- [ ] supprimer la partie sur la génération du rapport propremend dite = passe désormais par un wrapper python + templates jinja
- [ ] suppression des github workflows ?


---

Original description below

---


# DiBISO reporting

A Python library for generating bibliometric reports, developed at the [DiBISO](https://www.bibliotheques.universite-paris-saclay.fr/en/department-libraries-information-and-open-science-dibiso-and-its-missions).

For more details about this project, you can read our [technical report](https://universite-paris-saclay.hal.science/hal-05336463).

Install with:

```bash
pip install dibisoreporting
```

The library contains the following submodules:
  - `biso`: reporting for the BiSO (Open-Science Report)
  - `pubpart`: reporting about publications and partnerships


Homepage: https://pypi.org/project/dibisoreporting/

Documentation: https://dibiso-upsaclay.github.io/dibisoreporting/

Repository URL: https://github.com/dibiso-upsaclay/dibisoreporting

Repository DOI: https://doi.org/10.5281/zenodo.17251577

Technical report: https://universite-paris-saclay.hal.science/hal-05336463

Romain THOMAS 2025  
Department of Libraries, Information and Open Science (DiBISO)  
Université Paris-Saclay
