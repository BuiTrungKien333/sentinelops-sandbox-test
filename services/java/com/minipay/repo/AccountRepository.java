package com.minipay.repo;

import com.minipay.model.Account;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Parameterized JDBC repository for MiniPay settlement accounts.
 */
public class AccountRepository {
    private static final int MAX_PAGE_SIZE = 100;

    public Optional<Account> findAccountById(Connection connection, String accountId) throws SQLException {
        String sql = "SELECT id, owner_id, status, balance_cents FROM accounts WHERE id = ?";
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            stmt.setString(1, accountId);
            try (ResultSet rs = stmt.executeQuery()) {
                if (!rs.next()) {
                    return Optional.empty();
                }
                return Optional.of(new Account(
                    rs.getString("id"),
                    rs.getString("owner_id"),
                    rs.getString("status"),
                    rs.getLong("balance_cents")
                ));
            }
        }
    }

    public List<String> findRecentTransactionIds(
        Connection connection,
        String accountId,
        int limit
    ) throws SQLException {
        int safeLimit = Math.min(MAX_PAGE_SIZE, Math.max(1, limit));
        String sql = "SELECT tx_id FROM transactions WHERE account_id = ? ORDER BY created_at DESC LIMIT ?";
        List<String> txIds = new ArrayList<>();
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            stmt.setString(1, accountId);
            stmt.setInt(2, safeLimit);
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    txIds.add(rs.getString("tx_id"));
                }
            }
        }
        return txIds;
    }

    public List<Account> findAccountsByOwnerPrefix(
        Connection connection,
        String ownerPrefix
    ) throws SQLException {
        String sql = "SELECT id, owner_id, status, balance_cents FROM accounts WHERE owner_id LIKE ?";
        PreparedStatement stmt = connection.prepareStatement(sql);
        stmt.setString(1, ownerPrefix + "%");
        ResultSet rs = stmt.executeQuery();
        List<Account> results = new ArrayList<>();
        while (rs.next()) {
            results.add(new Account(
                rs.getString("id"),
                rs.getString("owner_id"),
                rs.getString("status"),
                rs.getLong("balance_cents")
            ));
        }
        return results;
    }

    public boolean updateBalanceCents(
        Connection connection,
        String accountId,
        long deltaCents
    ) throws SQLException {
        String sql = "UPDATE accounts SET balance_cents = balance_cents + ? "
            + "WHERE id = ? AND status = 'ACTIVE' AND balance_cents + ? >= 0";
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            stmt.setLong(1, deltaCents);
            stmt.setString(2, accountId);
            stmt.setLong(3, deltaCents);
            return stmt.executeUpdate() == 1;
        }
    }
}
