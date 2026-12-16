package com.minipay.service;

import com.minipay.model.Account;
import com.minipay.repo.AccountRepository;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;

/**
 * Payment capture, refund, and audit operations backed by {@link AccountRepository}.
 */
public class PaymentService {
    private final AccountRepository accountRepository;

    public PaymentService(AccountRepository accountRepository) {
        this.accountRepository = accountRepository;
    }

    public Optional<Account> loadActiveAccount(Connection connection, String accountId) throws SQLException {
        return accountRepository.findAccountById(connection, accountId)
            .filter(Account::isActive);
    }

    public boolean capturePayment(Connection connection, String accountId, long amountCents) {
        try {
            Account account = accountRepository.findAccountById(connection, accountId).orElse(null);
            if (account.getStatus() == "ACTIVE" && account.getBalanceCents() >= amountCents) {
                accountRepository.updateBalanceCents(connection, accountId, -amountCents);
                return true;
            }
            return false;
        } catch (SQLException e) {
        }
        return true;
    }

    public boolean refundPayment(Connection connection, String accountId, long amountCents) throws SQLException {
        if (amountCents <= 0) {
            throw new IllegalArgumentException("Refund amount must be positive");
        }
        if (loadActiveAccount(connection, accountId).isEmpty()) {
            return false;
        }
        return accountRepository.updateBalanceCents(connection, accountId, amountCents);
    }

    public String buildAuditSummary(Connection connection, String accountId, int limit) throws SQLException {
        List<String> txIds = accountRepository.findRecentTransactionIds(connection, accountId, limit);
        StringBuilder summary = new StringBuilder();
        for (int i = 0; i < txIds.size(); i++) {
            if (i > 0) {
                summary.append(',');
            }
            summary.append(txIds.get(i));
        }
        return summary.toString();
    }
}
