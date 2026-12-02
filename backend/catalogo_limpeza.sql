-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Tempo de geração: 02/12/2026 às 02:53
-- Versão do servidor: 10.4.32-MariaDB
-- Versão do PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Banco de dados: `catalogo_limpeza`
--

-- --------------------------------------------------------

--
-- Estrutura para tabela `administradores`
--

CREATE TABLE `administradores` (
  `id` int(11) NOT NULL,
  `usuario` varchar(100) NOT NULL,
  `senha_hash` varchar(255) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `administradores`
--

INSERT INTO `administradores` (`id`, `usuario`, `senha_hash`, `ativo`) VALUES
(1, 'master', '$argon2id$v=19$m=65536,t=3,p=4$wb5zeTtItYEG1ATuywpSDA$4NvoIqqqe8tEDl6GpXz3UG0qFYPbGxcab0MEAW9x6MA', 1);

-- --------------------------------------------------------

--
-- Estrutura para tabela `backoffice_historico_pedidos`
--

CREATE TABLE `backoffice_historico_pedidos` (
  `id` int(11) NOT NULL,
  `pedido_id` varchar(100) NOT NULL,
  `administrador_id` int(11) NOT NULL,
  `administrador` varchar(100) NOT NULL,
  `status_anterior` varchar(100) DEFAULT NULL,
  `novo_status` varchar(100) NOT NULL,
  `alterado_em` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Estrutura para tabela `itens_pedido`
--

CREATE TABLE `itens_pedido` (
  `id` int(11) NOT NULL,
  `pedido_id` int(11) NOT NULL,
  `produto_id` int(11) NOT NULL,
  `quantidade` int(11) NOT NULL,
  `preco_unitario` decimal(10,2) NOT NULL
) ;

--
-- Despejando dados para a tabela `itens_pedido`
--

INSERT INTO `itens_pedido` (`id`, `pedido_id`, `produto_id`, `quantidade`, `preco_unitario`) VALUES
(1, 1, 1, 2, 3.50),
(2, 2, 1, 5, 3.50),
(3, 3, 1, 6, 3.50);

-- --------------------------------------------------------

--
-- Estrutura para tabela `pedidos`
--

CREATE TABLE `pedidos` (
  `id` int(11) NOT NULL,
  `criado_em` datetime NOT NULL DEFAULT current_timestamp(),
  `nome_cliente` varchar(150) NOT NULL,
  `cpf` varchar(11) NOT NULL,
  `email` varchar(254) NOT NULL,
  `cep` varchar(8) NOT NULL,
  `logradouro` varchar(150) NOT NULL,
  `numero` varchar(15) NOT NULL,
  `complemento` varchar(100) DEFAULT NULL,
  `bairro` varchar(100) NOT NULL,
  `cidade` varchar(100) NOT NULL,
  `uf` varchar(2) NOT NULL,
  `forma_pagamento` varchar(30) NOT NULL,
  `total` decimal(12,2) NOT NULL,
  `status` varchar(50) NOT NULL DEFAULT 'pendente'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `pedidos`
--

INSERT INTO `pedidos` (`id`, `criado_em`, `nome_cliente`, `cpf`, `email`, `cep`, `logradouro`, `numero`, `complemento`, `bairro`, `cidade`, `uf`, `forma_pagamento`, `total`, `status`) VALUES
(1, '2026-11-20 21:47:18', 'Cliente de Teste', '52998224725', 'cliente@example.com', '89580000', 'Rua de Teste', '100', NULL, 'Centro', 'Fraiburgo', 'SC', 'pix', 7.00, 'pendente'),
(2, '2026-11-27 22:39:44', 'Cliente de Teste', '52998224725', 'cliente@example.com', '89580000', 'Rua de Teste', '100', NULL, 'Centro', 'Fraiburgo', 'SC', 'pix', 17.50, 'pendente'),
(3, '2026-11-28 21:38:46', 'Cliente de Teste', '52998224725', 'cliente@example.com', '89618000', 'Rua de Teste', '100', NULL, 'Centro', 'Fraiburgo', 'SC', 'cartao', 21.00, 'pendente');

-- --------------------------------------------------------

--
-- Estrutura para tabela `produtos`
--

CREATE TABLE `produtos` (
  `id` int(11) NOT NULL,
  `nome` varchar(150) NOT NULL,
  `descricao` text NOT NULL,
  `preco` decimal(10,2) NOT NULL,
  `imagem1` varchar(255) NOT NULL,
  `imagem2` varchar(255) NOT NULL,
  `imagem3` varchar(255) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT 1
) ;

--
-- Despejando dados para a tabela `produtos`
--

INSERT INTO `produtos` (`id`, `nome`, `descricao`, `preco`, `imagem1`, `imagem2`, `imagem3`, `ativo`) VALUES
(1, 'Detergente Neutro', 'Detergente neutro para lavagem de louças.', 3.50, '/media/produtos/bddc7ff7ef9b4ecc85ddea12963f0a56.jpg', '/media/produtos/0c3be749c560442db974350ea68d4c95.jpg', '/media/produtos/a5c854a852dc46648a813e9e4c706cf6.jpg', 1),
(2, 'Amaciante', 'Amanciante de Lavar roupas', 15.00, '/media/produtos/7a021114a68b44dd9cf39da5ece89da9.png', '/media/produtos/99a724552eae4fdebfe77e518bd8aecd.png', '/media/produtos/ee4fed47f6354435a15e3ccbe32cc02d.png', 1);

--
-- Índices para tabelas despejadas
--

--
-- Índices de tabela `administradores`
--
ALTER TABLE `administradores`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `usuario` (`usuario`);

--
-- Índices de tabela `backoffice_historico_pedidos`
--
ALTER TABLE `backoffice_historico_pedidos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_backoffice_historico_pedidos_pedido_id` (`pedido_id`);

--
-- Índices de tabela `itens_pedido`
--
ALTER TABLE `itens_pedido`
  ADD PRIMARY KEY (`id`),
  ADD KEY `pedido_id` (`pedido_id`),
  ADD KEY `produto_id` (`produto_id`);

--
-- Índices de tabela `pedidos`
--
ALTER TABLE `pedidos`
  ADD PRIMARY KEY (`id`);

--
-- Índices de tabela `produtos`
--
ALTER TABLE `produtos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_produtos_nome` (`nome`);

--
-- AUTO_INCREMENT para tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `administradores`
--
ALTER TABLE `administradores`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de tabela `backoffice_historico_pedidos`
--
ALTER TABLE `backoffice_historico_pedidos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de tabela `itens_pedido`
--
ALTER TABLE `itens_pedido`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de tabela `pedidos`
--
ALTER TABLE `pedidos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de tabela `produtos`
--
ALTER TABLE `produtos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restrições para tabelas despejadas
--

--
-- Restrições para tabelas `itens_pedido`
--
ALTER TABLE `itens_pedido`
  ADD CONSTRAINT `itens_pedido_ibfk_1` FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`),
  ADD CONSTRAINT `itens_pedido_ibfk_2` FOREIGN KEY (`produto_id`) REFERENCES `produtos` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
