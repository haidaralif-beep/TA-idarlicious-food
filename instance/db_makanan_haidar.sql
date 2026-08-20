-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: May 13, 2026 at 09:56 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_makanan_haidar`
--

-- --------------------------------------------------------

--
-- Table structure for table `tbl_detail_pesanan_haidar`
--

CREATE TABLE `tbl_detail_pesanan_haidar` (
  `id_detail_pesanan` int(11) NOT NULL,
  `id_pesanan` int(11) NOT NULL,
  `id_menu` int(11) NOT NULL,
  `jumlah` int(11) NOT NULL,
  `harga` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_detail_pesanan_haidar`
--

INSERT INTO `tbl_detail_pesanan_haidar` (`id_detail_pesanan`, `id_pesanan`, `id_menu`, `jumlah`, `harga`) VALUES
(80, 1, 45, 1, 20000),
(81, 1, 50, 1, 35000),
(82, 2, 48, 1, 15000),
(83, 2, 51, 1, 20000),
(84, 3, 51, 1, 20000),
(85, 4, 50, 1, 35000),
(86, 5, 21, 1, 10000),
(87, 5, 22, 1, 35000),
(88, 5, 26, 1, 20000),
(89, 6, 48, 1, 15000),
(90, 7, 49, 1, 15000),
(91, 8, 48, 1, 15000),
(92, 9, 48, 1, 15000),
(93, 10, 48, 1, 15000),
(94, 11, 48, 1, 15000),
(95, 12, 48, 1, 15000),
(96, 13, 48, 1, 15000),
(97, 14, 48, 1, 15000),
(98, 15, 36, 1, 15000),
(99, 15, 39, 1, 25000),
(100, 16, 48, 1, 15000),
(101, 17, 30, 1, 30000),
(102, 18, 49, 1, 15000);

-- --------------------------------------------------------

--
-- Table structure for table `tbl_kategori_haidar`
--

CREATE TABLE `tbl_kategori_haidar` (
  `id_kategori` int(11) NOT NULL,
  `nama_kategori` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_kategori_haidar`
--

INSERT INTO `tbl_kategori_haidar` (`id_kategori`, `nama_kategori`) VALUES
(1, 'makanan'),
(2, 'minuman'),
(3, 'snack'),
(4, 'dessert');

-- --------------------------------------------------------

--
-- Table structure for table `tbl_login_activity_haidar`
--

CREATE TABLE `tbl_login_activity_haidar` (
  `id_login` int(11) NOT NULL,
  `id_user` int(11) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `role` varchar(30) DEFAULT NULL,
  `ip_address` varchar(100) DEFAULT NULL,
  `login_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_login_activity_haidar`
--

INSERT INTO `tbl_login_activity_haidar` (`id_login`, `id_user`, `username`, `nama`, `role`, `ip_address`, `login_at`) VALUES
(1, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-02 15:01:36'),
(2, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-02 15:01:51'),
(3, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-02 20:11:18'),
(4, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-02 20:13:17'),
(5, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-02 20:19:27'),
(6, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-02 20:24:27'),
(7, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-02 20:24:59'),
(8, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-02 20:25:16'),
(9, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 10:57:10'),
(10, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-03 11:30:28'),
(11, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 11:31:29'),
(12, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-03 11:33:39'),
(13, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 11:49:19'),
(14, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 20:38:29'),
(15, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-03 20:43:55'),
(16, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-03 20:47:26'),
(17, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-03 20:52:32'),
(18, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-03 20:56:12'),
(19, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-03 20:57:22'),
(20, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 20:57:41'),
(21, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-03 22:22:41'),
(22, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-04 09:43:56'),
(23, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-04 10:31:40'),
(24, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-04 10:32:35'),
(25, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-04 10:33:23'),
(26, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-04 10:33:41'),
(27, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-04 13:49:38'),
(28, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-04 14:04:49'),
(29, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-11 08:38:24'),
(30, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 09:23:51'),
(31, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 09:25:03'),
(32, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 09:25:31'),
(33, 25, 'ariq', 'ariq evan', 'pembeli', '127.0.0.1', '2026-05-11 09:48:37'),
(34, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 09:49:06'),
(35, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 10:55:55'),
(36, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 10:56:37'),
(37, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 10:57:01'),
(38, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 11:00:17'),
(39, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:01:33'),
(40, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:02:00'),
(41, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 11:03:24'),
(42, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:04:03'),
(43, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:04:28'),
(44, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:04:41'),
(45, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:04:48'),
(46, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:05:22'),
(47, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:05:30'),
(48, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:05:40'),
(49, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:06:09'),
(50, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:06:44'),
(51, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-11 11:06:59'),
(52, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:08:08'),
(53, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 11:17:19'),
(54, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:17:45'),
(55, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:17:59'),
(56, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:18:06'),
(57, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:18:54'),
(58, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 11:22:28'),
(59, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:22:52'),
(60, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:23:16'),
(61, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:23:28'),
(62, 28, 'dzikri', 'dzikri yasar', 'pembeli', '127.0.0.1', '2026-05-11 11:25:16'),
(63, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:25:57'),
(64, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 11:26:11'),
(65, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:26:20'),
(66, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 11:27:03'),
(67, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 11:34:37'),
(68, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 11:50:07'),
(69, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 13:09:51'),
(70, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 13:13:09'),
(71, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 13:13:39'),
(72, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 13:13:57'),
(73, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 13:18:01'),
(74, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 13:18:45'),
(75, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 13:18:54'),
(76, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 13:21:24'),
(77, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 13:21:56'),
(78, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 13:22:40'),
(79, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-11 13:23:13'),
(80, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 13:24:32'),
(81, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 13:24:42'),
(82, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 13:31:03'),
(83, 28, 'dzikri', 'dzikri yasar', 'pembeli', '127.0.0.1', '2026-05-11 13:55:29'),
(84, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 15:31:33'),
(85, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 15:45:22'),
(86, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 15:45:45'),
(87, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 15:46:13'),
(88, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 15:49:50'),
(89, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-11 15:50:35'),
(90, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 15:51:37'),
(91, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 15:53:29'),
(92, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 15:54:12'),
(93, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 16:10:17'),
(94, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 16:10:53'),
(95, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 16:11:00'),
(96, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 16:11:25'),
(97, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 16:13:06'),
(98, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 16:13:14'),
(99, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 16:17:10'),
(100, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 16:17:30'),
(101, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 16:18:00'),
(102, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 16:54:25'),
(103, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 17:06:52'),
(104, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:07:11'),
(105, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:07:47'),
(106, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 17:07:53'),
(107, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 17:13:30'),
(108, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:13:51'),
(109, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 17:14:10'),
(110, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:26:06'),
(111, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-11 17:27:29'),
(112, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:28:32'),
(113, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-11 17:29:01'),
(114, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 17:29:08'),
(115, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-11 17:29:20'),
(116, 1, 'haidar', 'haidar alif', 'admin', '127.0.0.1', '2026-05-11 17:31:01'),
(117, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-11 17:31:36'),
(118, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-11 17:31:41'),
(119, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:27:48'),
(120, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-13 14:28:22'),
(121, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-13 14:28:35'),
(122, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:29:20'),
(123, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-13 14:30:02'),
(124, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-13 14:47:43'),
(125, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-13 14:48:30'),
(126, 26, 'peter', 'peter max', 'pembeli', '127.0.0.1', '2026-05-13 14:48:53'),
(127, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:49:48'),
(128, 27, 'iwan', 'iwan rianto', 'kurir', '127.0.0.1', '2026-05-13 14:50:16'),
(129, 28, 'dzikri', 'dzikri yasar', 'pembeli', '127.0.0.1', '2026-05-13 14:51:40'),
(130, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:52:11'),
(131, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:52:54'),
(132, 24, 'kurir', 'kurir', 'kurir', '127.0.0.1', '2026-05-13 14:53:12'),
(133, 23, 'kasir', 'kasir', 'kasir', '127.0.0.1', '2026-05-13 14:53:35');

-- --------------------------------------------------------

--
-- Table structure for table `tbl_menu_haidar`
--

CREATE TABLE `tbl_menu_haidar` (
  `id_menu` int(11) NOT NULL,
  `id_kategori` int(11) NOT NULL,
  `nama_menu` varchar(50) NOT NULL,
  `harga` int(11) NOT NULL,
  `stok` int(11) NOT NULL,
  `status` enum('tersedia','tidak tersedia') NOT NULL,
  `foto` varchar(255) DEFAULT NULL,
  `deskripsi` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_menu_haidar`
--

INSERT INTO `tbl_menu_haidar` (`id_menu`, `id_kategori`, `nama_menu`, `harga`, `stok`, `status`, `foto`, `deskripsi`) VALUES
(1, 1, 'ayam teriyaki', 20000, 3, 'tersedia', 'menu_1_1775985426.jpg', 'dari potongan ayam (biasanya paha atau dada) dimasak dengan saus teriyaki yang manis dan gurih, dibuat dari campuran kecap, gula, mirin/sake, dan jahe. Hidangan ini berciri khas warna coklat berkilau (glossy) dengan tekstur saus kental yang meresap sempurna ke dalam ayam.'),
(2, 1, 'iga bakar', 45000, 0, 'tidak tersedia', 'menu_2_1775985509.jpeg', 'hidangan khas Indonesia berbahan dasar iga sapi yang dipanggang atau dibakar, menghasilkan perpaduan rasa gurih, manis, dan aroma asap yang khas.'),
(3, 1, 'nasi goreng', 15000, 16, 'tersedia', 'menu_3_1775985564.jpeg', 'nasi yang digoreng dalam wajan dengan campuran bumbu seperti bawang merah, bawang putih, lada, kecap manis, dan sambal. Ciri khasnya adalah rasa gurih-manis yang kaya rempah dengan warna cokelat keemasan. Nasi goreng sering disajikan dengan telur (ceplok/dadar), ayam suwir, kerupuk, dan acar timun.'),
(4, 2, 'red velvet', 14000, 0, 'tidak tersedia', 'menu_4_1775985544.jpg', 'None'),
(5, 2, ' Teh leci', 15000, 19, 'tersedia', 'menu_5_1775985478.jpg', 'None'),
(6, 2, 'Strawberry Skies', 30000, 0, 'tidak tersedia', 'menu_6_1775985443.jpeg', 'None'),
(7, 1, 'nasi putih', 7000, 99, 'tersedia', 'menu_new_1775662157.jpeg', ''),
(8, 1, 'spaghetti', 15000, 32, 'tersedia', 'menu_8_1775985407.jpg', 'dari mie spaghetti direbus al dente (matang pas) dan disajikan dengan saus ragù. Saus Bolognese terbuat dari campuran daging cincang (sapi/campuran), tomat, bawang, wortel, seledri, dan bumbu-bumbu herbal seperti oregano atau basil.'),
(9, 3, 'rissol', 3000, 49, 'tersedia', 'menu_new_1775662787.jpg', 'gorengan modern yang renyah di luar dan creamy di dalam. Kulit risol tipis berisi campuran telur rebus, sosis atau smoked beef, keju, dan saus mayones yang melimpah.'),
(10, 2, ' Es kuwut', 12000, 29, 'tersedia', 'menu_new_1775663065.webp', ''),
(11, 2, 'air putih', 5000, 37, 'tersedia', 'menu_new_1775663109.jpg', ''),
(12, 4, 'pancakes', 15000, 35, 'tersedia', 'menu_new_1775663570.jpg', ''),
(13, 2, 'alvocado float', 20000, 49, 'tersedia', 'menu_new_1775663632.jpg', ''),
(14, 1, 'ikan bakar', 30000, 47, 'tersedia', 'menu_new_1775663670.jpg', 'hidangan laut atau air tawar yang dimasak dengan cara dipanggang di atas bara api atau arang.'),
(15, 4, 'Strawberry cake', 35000, 41, 'tersedia', 'menu_new_1775663723.jpg', ''),
(16, 4, 'tiramisu', 30000, 17, 'tersedia', 'menu_new_1775663763.jpg', ''),
(18, 3, 'cireng rujak', 10000, 29, 'tersedia', 'menu_new_1775664295.jpg', 'terbuat dari tepung tapioka (aci) yang dibentuk pipih lalu digoreng hingga renyah. Cireng memiliki tekstur unik: garing di luar namun kenyal di dalam. Keunikannya terletak pada cocolan \"sambal rujak\" yang kental, terbuat dari gula merah, asam jawa, dan cabai, menghasilkan perpaduan rasa gurih, manis, pedas, dan asam.'),
(19, 3, 'platter seafood', 20000, 58, 'tersedia', 'menu_new_1775664365.jpg', 'Sajian aneka hasil laut seperti udang, cumi, dan ikan yang dilapisi tepung bumbu, digoreng garing (deep-fried), dan disajikan dalam satu piring besar, seringkali dilengkapi saus cocolan.'),
(20, 1, 'udang bakar', 25000, 25, 'tersedia', 'menu_new_1775975730.jpg', ''),
(21, 3, 'pisang keju', 10000, 28, 'tersedia', 'menu_new_1775975804.jpg', ''),
(22, 1, 'cumi bakar', 35000, 42, 'tersedia', 'menu_new_1775984881.jpg', ''),
(23, 1, 'ayam cabe ijo', 30000, 49, 'tersedia', 'menu_new_1775984933.jpg', ''),
(24, 1, 'ayam fillet cabe garam', 30000, 29, 'tersedia', 'menu_new_1775984989.jpg', ''),
(25, 4, 'es campur', 15000, 44, 'tersedia', 'menu_new_1775985089.jpg', ''),
(26, 1, 'kerang saus padang', 20000, 34, 'tersedia', 'menu_new_1775985142.jpg', ''),
(27, 1, 'kwetiaw', 16000, 38, 'tersedia', 'menu_new_1775985191.jpg', ''),
(28, 1, 'mie ayam', 15000, 27, 'tersedia', 'menu_new_1775985238.jpg', ''),
(29, 4, 'black forest', 35000, 45, 'tersedia', 'menu_29_1775986815.jpg', ''),
(30, 4, 'cheesecake', 30000, 33, 'tersedia', 'menu_30_1775986805.jpg', ''),
(31, 4, 'apple pie', 25000, 27, 'tersedia', 'menu_31_1775986791.jpg', ''),
(32, 4, 'gelato', 25000, 23, 'tersedia', 'menu_32_1775986753.webp', ''),
(33, 4, 'ice cream sundae', 20000, 34, 'tersedia', 'menu_33_1775986733.jpg', ''),
(34, 4, 'salad buah', 15000, 30, 'tersedia', 'menu_34_1775986691.jpg', ''),
(35, 4, 'puding', 10000, 32, 'tersedia', 'menu_35_1775986675.jpg', ''),
(36, 4, 'brownies', 15000, 28, 'tersedia', 'menu_36_1775987279.jpg', ''),
(37, 4, 'churros', 20000, 35, 'tersedia', 'menu_37_1775987266.jpg', ''),
(38, 4, 'mochi', 10000, 60, 'tersedia', 'menu_38_1775987253.jpg', ''),
(39, 4, 'mango sticky rice', 25000, 37, 'tersedia', 'menu_39_1775987231.jpg', ''),
(40, 2, 'dalgona coffee', 35000, 30, 'tersedia', 'menu_40_1775989792.jpg', ''),
(41, 2, 'cheese tea', 25000, 29, 'tersedia', 'menu_41_1775989979.jpg', ''),
(42, 2, 'taro oreo smoothies', 35000, 60, 'tersedia', 'menu_42_1775989834.jpg', ''),
(43, 2, 'lemonade', 25000, 30, 'tersedia', 'menu_43_1775989879.jpg', ''),
(44, 2, 'taro milk tea', 20000, 31, 'tersedia', 'menu_44_1775989814.jpg', ''),
(45, 2, 'banana smoothies', 20000, 18, 'tersedia', 'menu_45_1775988591.jpg', ''),
(46, 2, 'lemon tea', 15000, 28, 'tersedia', 'menu_46_1775988605.jpg', ''),
(47, 2, 'fresh orange juice', 20000, 45, 'tersedia', 'menu_47_1775988633.jpeg', ''),
(48, 2, 'iced chocolate', 15000, 9, 'tersedia', 'menu_48_1775988679.webp', ''),
(49, 1, 'sate ayam', 15000, 64, 'tersedia', 'menu_49_1775988322.jpg', ''),
(50, 1, 'sop iga', 35000, 45, 'tersedia', 'menu_50_1775988304.jpg', ''),
(51, 1, 'chicken katsu', 20000, 52, 'tersedia', 'menu_51_1775988285.jpg', '');

-- --------------------------------------------------------

--
-- Table structure for table `tbl_pembayaran_haidar`
--

CREATE TABLE `tbl_pembayaran_haidar` (
  `id_pembayaran` int(11) NOT NULL,
  `id_pesanan` int(11) NOT NULL,
  `metode_bayar` varchar(20) NOT NULL,
  `metode_pembayaran` varchar(50) DEFAULT NULL,
  `alamat_pengirim` text DEFAULT NULL,
  `bukti_pembayaran` varchar(255) DEFAULT NULL,
  `status_verifikasi` varchar(20) DEFAULT 'pending',
  `no_rek` varchar(50) DEFAULT NULL,
  `status_bayar` varchar(20) NOT NULL DEFAULT 'pending',
  `tgl_bayar` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_pembayaran_haidar`
--

INSERT INTO `tbl_pembayaran_haidar` (`id_pembayaran`, `id_pesanan`, `metode_bayar`, `metode_pembayaran`, `alamat_pengirim`, `bukti_pembayaran`, `status_verifikasi`, `no_rek`, `status_bayar`, `tgl_bayar`) VALUES
(33, 1, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778472080_d5232fd7.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 11:01:20'),
(34, 2, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778472231_cb389442.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 11:03:51'),
(35, 3, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778473057_e1902357.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 11:17:37'),
(36, 4, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778473364_21d7f3e3.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 11:22:44'),
(37, 5, 'transfer', 'transfer', 'jawa barat, kota cimahi, kec.cimahi utara, kel.cipageran asri kp.anggaraja', 'bukti_1778473549_ed23608b.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 11:25:49'),
(38, 6, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778479980_f2c27ec5.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 13:13:00'),
(39, 7, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778480474_4bc51fb7.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 13:21:14'),
(40, 8, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778489115_16b76ea7.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 15:45:15'),
(41, 9, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 15:52:15'),
(42, 10, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 16:10:08'),
(43, 11, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 16:17:22'),
(44, 12, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 16:54:19'),
(45, 13, 'transfer', 'transfer', NULL, 'bukti_1778494024_8cc935e2.jpg', 'valid', '7220583702', 'sudah bayar', '2026-05-11 17:07:04'),
(46, 14, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 17:13:42'),
(47, 15, 'qris', 'qris', NULL, NULL, 'valid', NULL, 'sudah bayar', '2026-05-11 17:25:57'),
(48, 16, 'transfer', 'transfer', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', 'bukti_1778657346_c6888b38.png', 'valid', '7220583702', 'sudah bayar', '2026-05-13 14:29:06'),
(49, 17, 'qris', 'qris', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', NULL, 'valid', '7220583702', 'sudah bayar', '2026-05-13 14:49:28'),
(50, 18, 'transfer', 'transfer', 'jawa barat, kota cimahi, kec.cimahi utara, kel.cipageran asri kp.anggaraja', 'bukti_1778658721_165bb091.png', 'valid', '7220583702', 'sudah bayar', '2026-05-13 14:52:01');

-- --------------------------------------------------------

--
-- Table structure for table `tbl_pengiriman_haidar`
--

CREATE TABLE `tbl_pengiriman_haidar` (
  `nama_pengirim` varchar(100) NOT NULL,
  `id_pengiriman` int(10) NOT NULL,
  `id_pesanan` int(10) NOT NULL,
  `alamat_kirim` varchar(100) NOT NULL,
  `status_pengiriman` enum('siap dikirim','sedang di antar','selesai','') NOT NULL,
  `tgl_kirim` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `tbl_pesanan_haidar`
--

CREATE TABLE `tbl_pesanan_haidar` (
  `id_pesanan` int(11) NOT NULL,
  `id_user` int(11) NOT NULL,
  `tgl_pesan` datetime NOT NULL,
  `total_harga` int(11) NOT NULL,
  `ongkir` int(11) DEFAULT 0,
  `metode_pembayaran` varchar(20) DEFAULT NULL,
  `status_pesanan` varchar(40) NOT NULL DEFAULT 'menunggu konfirmasi',
  `tipe_pesanan` varchar(10) DEFAULT 'delivery',
  `status_pengiriman` varchar(30) DEFAULT NULL,
  `kurir_id` int(11) DEFAULT NULL,
  `tgl_diproses` datetime DEFAULT NULL,
  `tgl_siap_dikirim` datetime DEFAULT NULL,
  `tgl_dikirim` datetime DEFAULT NULL,
  `tgl_selesai` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_pesanan_haidar`
--

INSERT INTO `tbl_pesanan_haidar` (`id_pesanan`, `id_user`, `tgl_pesan`, `total_harga`, `ongkir`, `metode_pembayaran`, `status_pesanan`, `tipe_pesanan`, `status_pengiriman`, `kurir_id`, `tgl_diproses`, `tgl_siap_dikirim`, `tgl_dikirim`, `tgl_selesai`) VALUES
(1, 26, '2026-05-11 11:01:20', 55000, 0, 'transfer', 'selesai', 'delivery', 'selesai', 24, '2026-05-11 11:01:41', '2026-05-11 11:01:49', '2026-05-11 11:01:49', '2026-05-11 11:06:11'),
(2, 26, '2026-05-11 11:03:51', 35000, 0, 'transfer', 'selesai', 'delivery', 'selesai', 27, '2026-05-11 11:04:52', '2026-05-11 11:04:54', '2026-05-11 11:04:54', '2026-05-11 11:18:56'),
(3, 26, '2026-05-11 11:17:37', 20000, 0, 'transfer', 'selesai', 'delivery', 'selesai', 24, '2026-05-11 11:17:49', '2026-05-11 11:23:02', '2026-05-11 11:23:02', '2026-05-11 13:24:34'),
(4, 26, '2026-05-11 11:22:44', 35000, 0, 'transfer', 'selesai', 'delivery', 'selesai', 27, '2026-05-11 11:23:04', '2026-05-11 11:23:09', '2026-05-11 11:23:09', '2026-05-11 11:26:22'),
(5, 28, '2026-05-11 11:25:49', 65000, 0, 'transfer', 'selesai', 'delivery', 'selesai', 27, '2026-05-11 11:26:01', '2026-05-11 11:26:03', '2026-05-11 11:26:22', '2026-05-11 11:34:28'),
(6, 26, '2026-05-11 13:13:00', 20000, 5000, 'transfer', 'selesai', 'delivery', 'selesai', 27, '2026-05-11 13:13:47', '2026-05-11 13:13:49', '2026-05-11 13:13:49', '2026-05-11 13:22:30'),
(7, 26, '2026-05-11 13:21:14', 20000, 5000, 'transfer', 'selesai', 'delivery', 'selesai', 27, '2026-05-11 13:21:41', '2026-05-11 13:21:43', '2026-05-11 13:22:30', '2026-05-11 13:24:44'),
(8, 26, '2026-05-11 15:45:15', 20000, 5000, 'transfer', 'selesai', 'delivery', 'selesai', 24, '2026-05-11 15:45:33', '2026-05-11 15:45:36', '2026-05-11 15:45:36', '2026-05-11 15:46:06'),
(9, 26, '2026-05-11 15:52:15', 15000, 0, 'qris', 'selesai', 'pickup', 'selesai', 24, '2026-05-11 15:52:15', '2026-05-11 17:07:40', '2026-05-11 17:07:40', '2026-05-11 17:07:59'),
(10, 26, '2026-05-11 16:10:08', 15000, 0, 'qris', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 16:10:08', '2026-05-11 17:14:03', NULL, NULL),
(11, 26, '2026-05-11 16:17:22', 15000, 0, 'qris', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 16:17:22', '2026-05-11 17:27:20', NULL, NULL),
(12, 26, '2026-05-11 16:54:19', 15000, 0, 'qris', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 16:54:19', '2026-05-11 17:28:38', NULL, NULL),
(13, 26, '2026-05-11 17:07:04', 15000, 0, 'transfer', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 17:26:54', '2026-05-11 17:28:42', NULL, NULL),
(14, 26, '2026-05-11 17:13:42', 15000, 0, 'qris', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 17:13:42', '2026-05-11 17:26:47', NULL, NULL),
(15, 26, '2026-05-11 17:25:57', 40000, 0, 'qris', 'siap diambil', 'pickup', 'siap diambil', NULL, '2026-05-11 17:25:57', '2026-05-11 17:28:47', NULL, NULL),
(16, 26, '2026-05-13 14:29:06', 20000, 5000, 'transfer', 'siap dikirim', 'delivery', 'menunggu kurir', 24, '2026-05-13 14:29:31', '2026-05-13 14:29:47', NULL, NULL),
(17, 26, '2026-05-13 14:49:28', 35000, 5000, 'qris', 'selesai', 'delivery', 'selesai', 27, '2026-05-13 14:50:00', '2026-05-13 14:50:04', '2026-05-13 14:50:04', '2026-05-13 14:50:20'),
(18, 28, '2026-05-13 14:52:01', 20000, 5000, 'transfer', 'selesai', 'delivery', 'selesai', 24, '2026-05-13 14:52:28', '2026-05-13 14:52:32', '2026-05-13 14:52:32', '2026-05-13 14:53:23');

-- --------------------------------------------------------

--
-- Table structure for table `tbl_ulasan_haidar`
--

CREATE TABLE `tbl_ulasan_haidar` (
  `id_ulasan` int(11) NOT NULL,
  `id_pesanan` int(11) NOT NULL,
  `id_menu` int(11) NOT NULL,
  `id_user` int(11) NOT NULL,
  `rating` tinyint(4) NOT NULL,
  `ulasan` text DEFAULT NULL,
  `tgl_ulasan` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `tbl_user_haidar`
--

CREATE TABLE `tbl_user_haidar` (
  `id_user` int(11) NOT NULL,
  `nama` varchar(50) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(225) NOT NULL,
  `role` enum('admin','pembeli','kasir','kurir') NOT NULL,
  `alamat` text DEFAULT NULL,
  `telp` varchar(20) DEFAULT NULL,
  `status_kurir` varchar(20) DEFAULT 'tersedia'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_user_haidar`
--

INSERT INTO `tbl_user_haidar` (`id_user`, `nama`, `username`, `password`, `role`, `alamat`, `telp`, `status_kurir`) VALUES
(1, 'haidar alif', 'haidar', 'scrypt:32768:8:1$2m5wGjTZSOJIURBi$77a444f36d04f992922d32fc8ae4902e9742e2f3d0390ab14c00920584a770b6973582071f3fa473d1977d7d0f69f66b5b908dfcdc5d960b49867b9f17f471c0', 'admin', NULL, NULL, 'tersedia'),
(23, 'kasir', 'kasir', 'scrypt:32768:8:1$i65LDmw0bWEuRhdw$42dd155e095881319a118a2e22a9793f1c609fdde662e029fc5483dc4edb699f07947ec164ed0b0c7f3e189de4798408b9f63333b73cf3410eee661b7b79851a', 'kasir', NULL, NULL, 'tersedia'),
(24, 'kurir', 'kurir', 'scrypt:32768:8:1$7Qew9XLvBNa5d9Eu$57e3f9387027b5ad86b598cac2835381e8e0f9635ee1d93606467986dc644ee986190c8e5729fb081672a21b99dce4856eb2019e570f6366134634415dd6441b', 'kurir', NULL, NULL, 'tersedia'),
(26, 'peter max', 'peter', 'scrypt:32768:8:1$mhXFClWy1o6XJw1B$6bd22ad945681c8c883942a041231d8f0eec75ddb9049d3f58118b95bda5804e4602ae8c41fe7eb8b9583492794ba83a61fcd2951b1109b5230e50fe1c869d33', 'pembeli', 'Jawa Barat, Kota Cimahi, Cimahi Utara, Jl Puri Kencana 1', '32687429123123', 'tersedia'),
(27, 'iwan rianto', 'iwan', 'scrypt:32768:8:1$5YG2YmTzIA3yrNhi$1d1b9f5b3759f0b36463f6dc29fa6f517d7c44d35debde6c84c867de8e890cc652e4fd64b1892e1dab61a0b409d7240136f6da5e0205d82d2237777756a9afb6', 'kurir', NULL, '74385954834831', 'tersedia'),
(28, 'dzikri yasar', 'dzikri', 'scrypt:32768:8:1$MuxGNGrPak6TnjPl$468276f3ba90e54e28557391bb9535cab26879be30eb6a88f329e77f7cc194543f74749809ffd56769fd9728cf0ba7923f8cf0f2cc61ce36b9e0e2341b46a9d4', 'pembeli', 'jawa barat, kota cimahi, kec.cimahi utara, kel.cipageran asri kp.anggaraja', '8454331456532', 'tersedia');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `tbl_detail_pesanan_haidar`
--
ALTER TABLE `tbl_detail_pesanan_haidar`
  ADD PRIMARY KEY (`id_detail_pesanan`),
  ADD KEY `id_pesanan` (`id_pesanan`),
  ADD KEY `id_menu` (`id_menu`);

--
-- Indexes for table `tbl_kategori_haidar`
--
ALTER TABLE `tbl_kategori_haidar`
  ADD PRIMARY KEY (`id_kategori`);

--
-- Indexes for table `tbl_login_activity_haidar`
--
ALTER TABLE `tbl_login_activity_haidar`
  ADD PRIMARY KEY (`id_login`),
  ADD KEY `idx_login_activity_user` (`id_user`),
  ADD KEY `idx_login_activity_at` (`login_at`);

--
-- Indexes for table `tbl_menu_haidar`
--
ALTER TABLE `tbl_menu_haidar`
  ADD PRIMARY KEY (`id_menu`),
  ADD KEY `id_kategori` (`id_kategori`);

--
-- Indexes for table `tbl_pembayaran_haidar`
--
ALTER TABLE `tbl_pembayaran_haidar`
  ADD PRIMARY KEY (`id_pembayaran`),
  ADD KEY `id_pesanan` (`id_pesanan`);

--
-- Indexes for table `tbl_pengiriman_haidar`
--
ALTER TABLE `tbl_pengiriman_haidar`
  ADD PRIMARY KEY (`id_pengiriman`),
  ADD UNIQUE KEY `id_pesanan` (`id_pesanan`);

--
-- Indexes for table `tbl_pesanan_haidar`
--
ALTER TABLE `tbl_pesanan_haidar`
  ADD PRIMARY KEY (`id_pesanan`),
  ADD KEY `id_user` (`id_user`);

--
-- Indexes for table `tbl_ulasan_haidar`
--
ALTER TABLE `tbl_ulasan_haidar`
  ADD PRIMARY KEY (`id_ulasan`),
  ADD UNIQUE KEY `uq_ulasan_order_menu_user` (`id_pesanan`,`id_menu`,`id_user`);

--
-- Indexes for table `tbl_user_haidar`
--
ALTER TABLE `tbl_user_haidar`
  ADD PRIMARY KEY (`id_user`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `tbl_detail_pesanan_haidar`
--
ALTER TABLE `tbl_detail_pesanan_haidar`
  MODIFY `id_detail_pesanan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=103;

--
-- AUTO_INCREMENT for table `tbl_kategori_haidar`
--
ALTER TABLE `tbl_kategori_haidar`
  MODIFY `id_kategori` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `tbl_login_activity_haidar`
--
ALTER TABLE `tbl_login_activity_haidar`
  MODIFY `id_login` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=134;

--
-- AUTO_INCREMENT for table `tbl_menu_haidar`
--
ALTER TABLE `tbl_menu_haidar`
  MODIFY `id_menu` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=52;

--
-- AUTO_INCREMENT for table `tbl_pembayaran_haidar`
--
ALTER TABLE `tbl_pembayaran_haidar`
  MODIFY `id_pembayaran` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=51;

--
-- AUTO_INCREMENT for table `tbl_pesanan_haidar`
--
ALTER TABLE `tbl_pesanan_haidar`
  MODIFY `id_pesanan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT for table `tbl_ulasan_haidar`
--
ALTER TABLE `tbl_ulasan_haidar`
  MODIFY `id_ulasan` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `tbl_user_haidar`
--
ALTER TABLE `tbl_user_haidar`
  MODIFY `id_user` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=29;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `tbl_detail_pesanan_haidar`
--
ALTER TABLE `tbl_detail_pesanan_haidar`
  ADD CONSTRAINT `tbl_detail_pesanan_haidar_ibfk_2` FOREIGN KEY (`id_menu`) REFERENCES `tbl_menu_haidar` (`id_menu`),
  ADD CONSTRAINT `tbl_detail_pesanan_haidar_ibfk_3` FOREIGN KEY (`id_pesanan`) REFERENCES `tbl_pesanan_haidar` (`id_pesanan`);

--
-- Constraints for table `tbl_menu_haidar`
--
ALTER TABLE `tbl_menu_haidar`
  ADD CONSTRAINT `fk_menu_kategori` FOREIGN KEY (`id_kategori`) REFERENCES `tbl_kategori_haidar` (`id_kategori`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `tbl_pembayaran_haidar`
--
ALTER TABLE `tbl_pembayaran_haidar`
  ADD CONSTRAINT `tbl_pembayaran_haidar_ibfk_1` FOREIGN KEY (`id_pesanan`) REFERENCES `tbl_pesanan_haidar` (`id_pesanan`);

--
-- Constraints for table `tbl_pengiriman_haidar`
--
ALTER TABLE `tbl_pengiriman_haidar`
  ADD CONSTRAINT `tbl_pengiriman_haidar_ibfk_1` FOREIGN KEY (`id_pesanan`) REFERENCES `tbl_pesanan_haidar` (`id_pesanan`);

--
-- Constraints for table `tbl_pesanan_haidar`
--
ALTER TABLE `tbl_pesanan_haidar`
  ADD CONSTRAINT `tbl_pesanan_haidar_ibfk_1` FOREIGN KEY (`id_user`) REFERENCES `tbl_user_haidar` (`id_user`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
