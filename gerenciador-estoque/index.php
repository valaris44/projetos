<?php

declare(strict_types=1);

session_start();
if (!isset($_SESSION['token_csrf'])) {
    $_SESSION['token_csrf'] = bin2hex(random_bytes(32));
}

function escapar(mixed $valor): string
{
    return htmlspecialchars((string) $valor, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

try {
    $pdo = require __DIR__ . '/config.php';
} catch (Throwable $erro) {
    error_log($erro->getMessage());
    http_response_code(500);
    ?><!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Banco indisponível</title>
    <body><h1>Não foi possível conectar ao banco de dados.</h1><p>Confira a configuração do MySQL e tente novamente.</p></body></html><?php
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    try {
        $tokenRecebido = (string) ($_POST['token_csrf'] ?? '');
        if (!hash_equals($_SESSION['token_csrf'], $tokenRecebido)) {
            throw new RuntimeException('Sessão expirada. Atualize a página e tente novamente.');
        }

        $acao = (string) ($_POST['acao'] ?? '');
        if ($acao === 'criar_produto') {
            $codigo = strtoupper(trim((string) ($_POST['codigo'] ?? '')));
            $nome = trim((string) ($_POST['nome'] ?? ''));
            $categoria = trim((string) ($_POST['categoria'] ?? ''));
            $quantidade = filter_var($_POST['quantidade'] ?? null, FILTER_VALIDATE_INT);
            $estoqueMinimo = filter_var($_POST['estoque_minimo'] ?? null, FILTER_VALIDATE_INT);
            if ($codigo === '' || $nome === '' || mb_strlen($codigo) > 40 || mb_strlen($nome) > 120) {
                throw new InvalidArgumentException('Informe um código e um nome válidos.');
            }
            if ($quantidade === false || $quantidade < 0 || $estoqueMinimo === false || $estoqueMinimo < 0) {
                throw new InvalidArgumentException('Quantidade e estoque mínimo devem ser números inteiros não negativos.');
            }

            $pdo->beginTransaction();
            $inserir = $pdo->prepare('INSERT INTO produtos (codigo, nome, categoria, quantidade, estoque_minimo) VALUES (:codigo, :nome, :categoria, :quantidade, :minimo)');
            $inserir->execute(['codigo' => $codigo, 'nome' => $nome, 'categoria' => $categoria, 'quantidade' => $quantidade, 'minimo' => $estoqueMinimo]);
            $produtoId = (int) $pdo->lastInsertId();
            if ($quantidade > 0) {
                $movimento = $pdo->prepare("INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao) VALUES (?, 'entrada', ?, 'Estoque inicial')");
                $movimento->execute([$produtoId, $quantidade]);
            }
            $pdo->commit();
            $_SESSION['mensagem'] = 'Produto cadastrado com sucesso.';
        } elseif ($acao === 'movimentar_estoque') {
            $produtoId = filter_var($_POST['produto_id'] ?? null, FILTER_VALIDATE_INT);
            $quantidade = filter_var($_POST['quantidade'] ?? null, FILTER_VALIDATE_INT);
            $tipo = (string) ($_POST['tipo'] ?? '');
            $observacao = trim((string) ($_POST['observacao'] ?? ''));
            if ($produtoId === false || $produtoId < 1 || $quantidade === false || $quantidade < 1 || $quantidade > 100000) {
                throw new InvalidArgumentException('Informe um produto e uma quantidade válida.');
            }
            if (!in_array($tipo, ['entrada', 'saida'], true)) {
                throw new InvalidArgumentException('Tipo de movimentação inválido.');
            }

            $pdo->beginTransaction();
            $consulta = $pdo->prepare('SELECT quantidade FROM produtos WHERE id = ? FOR UPDATE');
            $consulta->execute([$produtoId]);
            $produto = $consulta->fetch();
            if (!$produto) {
                throw new InvalidArgumentException('Produto não encontrado.');
            }
            $saldoAtual = (int) $produto['quantidade'];
            if ($tipo === 'saida' && $quantidade > $saldoAtual) {
                throw new InvalidArgumentException('A saída não pode ser maior que o saldo disponível.');
            }
            $novoSaldo = $tipo === 'entrada' ? $saldoAtual + $quantidade : $saldoAtual - $quantidade;
            $atualizar = $pdo->prepare('UPDATE produtos SET quantidade = ? WHERE id = ?');
            $atualizar->execute([$novoSaldo, $produtoId]);
            $movimento = $pdo->prepare('INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao) VALUES (?, ?, ?, ?)');
            $movimento->execute([$produtoId, $tipo, $quantidade, mb_substr($observacao, 0, 180)]);
            $pdo->commit();
            $_SESSION['mensagem'] = 'Movimentação registrada.';
        } else {
            throw new InvalidArgumentException('Ação desconhecida.');
        }

        header('Location: index.php');
        exit;
    } catch (Throwable $erro) {
        if ($pdo->inTransaction()) {
            $pdo->rollBack();
        }
        $mensagemErro = $erro instanceof InvalidArgumentException || $erro instanceof RuntimeException
            ? $erro->getMessage()
            : 'Não foi possível salvar. Verifique se o código do produto já existe.';
        if (!$erro instanceof InvalidArgumentException && !$erro instanceof RuntimeException) {
            error_log($erro->getMessage());
        }
    }
}

$mensagem = $_SESSION['mensagem'] ?? '';
unset($_SESSION['mensagem']);
$produtos = $pdo->query('SELECT id, codigo, nome, categoria, quantidade, estoque_minimo FROM produtos ORDER BY nome')->fetchAll();
$movimentacoes = $pdo->query('SELECT m.tipo, m.quantidade, m.observacao, m.criada_em, p.nome AS produto_nome FROM movimentacoes m JOIN produtos p ON p.id = m.produto_id ORDER BY m.id DESC LIMIT 8')->fetchAll();
$totalProdutos = count($produtos);
$itensBaixos = count(array_filter($produtos, static fn (array $produto): bool => (int) $produto['quantidade'] <= (int) $produto['estoque_minimo']));
?>
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Cadastro de produtos e controle de movimentações de estoque.">
  <title>Estoque em Dia</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="estilos.css">
</head>
<body>
  <header class="topo"><a class="marca" href="index.php"><span class="marca-icone">E</span><span>ESTOQUE <strong>EM DIA</strong></span></a><span class="status-topo"><i></i> Controle local</span></header>
  <main class="pagina">
    <section class="cabecalho-pagina"><div><p class="sobretitulo">PAINEL DE CONTROLE</p><h1>Seu estoque,<br><em>sob controle.</em></h1><p class="descricao">Acompanhe produtos, saldos e movimentações em um só lugar.</p></div><div class="data-hoje"><?= escapar(date('d/m/Y')) ?><small>VISÃO GERAL</small></div></section>
    <?php if (!empty($mensagemErro)): ?><div class="alerta alerta-erro" role="alert"><?= escapar($mensagemErro) ?></div><?php endif; ?>
    <?php if ($mensagem !== ''): ?><div class="alerta alerta-ok" role="status"><?= escapar($mensagem) ?></div><?php endif; ?>
    <section class="indicadores" aria-label="Resumo do estoque"><article><span>PRODUTOS CADASTRADOS</span><strong><?= $totalProdutos ?></strong><small>itens no catálogo</small></article><article class="indicador-alerta"><span>NO ESTOQUE MÍNIMO</span><strong><?= $itensBaixos ?></strong><small>precisam de atenção</small></article></section>
    <div class="conteudo-grid">
      <section class="secao-produtos"><div class="titulo-secao"><div><p class="sobretitulo">CATÁLOGO</p><h2>Produtos</h2></div><span class="contador"><?= $totalProdutos ?> itens</span></div>
        <div class="tabela-rolagem"><table><thead><tr><th>Produto</th><th>Código</th><th>Saldo</th><th>Movimentar</th></tr></thead><tbody>
        <?php if (!$produtos): ?><tr><td class="vazio" colspan="4">Nenhum produto cadastrado. Use o formulário ao lado para começar.</td></tr><?php endif; ?>
        <?php foreach ($produtos as $produto): $baixo = (int) $produto['quantidade'] <= (int) $produto['estoque_minimo']; ?>
          <tr><td><strong><?= escapar($produto['nome']) ?></strong><small><?= escapar($produto['categoria'] ?: 'Sem categoria') ?></small></td><td class="codigo"><?= escapar($produto['codigo']) ?></td><td><span class="saldo <?= $baixo ? 'saldo-baixo' : '' ?>"><?= (int) $produto['quantidade'] ?></span><small>Mín. <?= (int) $produto['estoque_minimo'] ?></small></td><td><form class="form-movimento" method="post"><input type="hidden" name="token_csrf" value="<?= escapar($_SESSION['token_csrf']) ?>"><input type="hidden" name="acao" value="movimentar_estoque"><input type="hidden" name="produto_id" value="<?= (int) $produto['id'] ?>"><select name="tipo" aria-label="Tipo de movimentação para <?= escapar($produto['nome']) ?>"><option value="entrada">+ Entrada</option><option value="saida">− Saída</option></select><input name="quantidade" type="number" min="1" max="100000" required aria-label="Quantidade"><button type="submit" aria-label="Salvar movimentação para <?= escapar($produto['nome']) ?>">OK</button></form></td></tr>
        <?php endforeach; ?></tbody></table></div>
      </section>
      <aside class="painel-lateral"><section class="form-produto"><p class="sobretitulo">NOVO CADASTRO</p><h2>Adicionar produto</h2><form method="post"><input type="hidden" name="token_csrf" value="<?= escapar($_SESSION['token_csrf']) ?>"><input type="hidden" name="acao" value="criar_produto"><label>Código<input name="codigo" required maxlength="40" placeholder="Ex.: CAB-001"></label><label>Nome do produto<input name="nome" required maxlength="120" placeholder="Ex.: Cabo USB-C"></label><label>Categoria<input name="categoria" maxlength="80" placeholder="Ex.: Acessórios"></label><div class="campo-duplo"><label>Saldo inicial<input name="quantidade" type="number" min="0" max="100000" value="0" required></label><label>Estoque mínimo<input name="estoque_minimo" type="number" min="0" max="100000" value="3" required></label></div><button class="botao-principal" type="submit">Salvar produto <span>↗</span></button></form></section>
      <section class="historico"><p class="sobretitulo">ATIVIDADE RECENTE</p><h2>Movimentações</h2><?php if (!$movimentacoes): ?><p class="sem-atividade">As movimentações aparecerão aqui.</p><?php endif; ?><?php foreach ($movimentacoes as $movimento): ?><div class="linha-historico"><span class="movimento-icone <?= $movimento['tipo'] === 'entrada' ? 'entrada' : 'saida' ?>"><?= $movimento['tipo'] === 'entrada' ? '+' : '−' ?></span><div><strong><?= escapar($movimento['produto_nome']) ?></strong><small><?= escapar($movimento['observacao'] ?: ucfirst($movimento['tipo'])) ?> · <?= escapar(date('d/m H:i', strtotime($movimento['criada_em']))) ?></small></div><b><?= $movimento['tipo'] === 'entrada' ? '+' : '−' ?><?= (int) $movimento['quantidade'] ?></b></div><?php endforeach; ?></section></aside>
    </div>
    <footer class="rodape">Estoque em Dia <span>Projeto demonstrativo · PHP e MySQL</span></footer>
  </main>
</body>
</html>
