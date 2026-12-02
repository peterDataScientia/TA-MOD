$ErrorActionPreference = "Stop"
$Project = Split-Path -Parent $PSScriptRoot
$Folders = @("01_LITERATURE/Main_Articles","01_LITERATURE/Supporting_Information","02_COMPOUNDS/Raw","02_COMPOUNDS/SDF","02_COMPOUNDS/SMILES","02_COMPOUNDS/Quality_Control","03_PROTEIN/FASTA","03_PROTEIN/Templates","03_PROTEIN/Models","03_PROTEIN/Validation","04_DOCKING/Receptor","04_DOCKING/Ligands","04_DOCKING/Results","05_MD","06_ANALYSIS","07_RESULTS","08_SCRIPTS","09_LOGS","10_MANUSCRIPT")
foreach ($Folder in $Folders) {
    New-Item -ItemType Directory -Path (Join-Path $Project $Folder) -Force | Out-Null
}
Write-Host "Project ready: $Project"
