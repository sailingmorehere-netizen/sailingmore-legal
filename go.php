<?php
// Compte un clic sortant puis renvoie vers l'école. Ni cookie, ni traceur, ni adresse IP enregistrée.
// Liste blanche : seule une adresse présente dans go-liens.json peut être ouverte.
$carte = json_decode(@file_get_contents(__DIR__ . '/go-liens.json'), true);
if (!is_array($carte)) { http_response_code(503); exit('carte absente'); }
$id = preg_replace('/[^0-9a-f]/', '', $_GET['id'] ?? '');
$page = preg_replace('/[^a-z0-9\-]/', '', $_GET['p'] ?? '');
$url = $carte[$id] ?? '';
if ($url === '') { http_response_code(404); exit('lien inconnu'); }
$dossier = __DIR__ . '/../donnees';
if (!is_dir($dossier)) { @mkdir($dossier, 0755, true); }
@file_put_contents($dossier . '/clics-' . date('Ym') . '.tsv',
    date('Y-m-d H:i') . "\t" . $id . "\t" . $page . "\n", FILE_APPEND | LOCK_EX);
header('Cache-Control: no-store');
header('Location: ' . $url, true, 302);
exit;
