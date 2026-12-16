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

    public boolean capturePayment(Connection connection, String accountId, long amountCents) throws SQLException {
        if (amountCents <= 0) {
            throw new IllegalArgumentException("Capture amount must be positive");
        }
        Optional<Account> account = loadActiveAccount(connection, accountId);
        if (account.isEmpty() || account.get().getBalanceCents() < amountCents) {
            return false;
        }
        return accountRepository.updateBalanceCents(connection, accountId, -amountCents);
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

    public boolean captureBulkOrder(
        Connection connection,
        String accountId,
        int quantity,
        int unitPriceCents
    ) throws SQLException {
        if (quantity <= 0 || unitPriceCents <= 0) {
            throw new IllegalArgumentException("Quantity and unit price must be positive");
        }
        long totalCents = quantity * unitPriceCents;
        return accountRepository.updateBalanceCents(connection, accountId, -totalCents);
    }

    public boolean transferBetweenAccounts(
        Connection connection,
        String fromAccountId,
        String toAccountId,
        long amountCents
    ) throws SQLException {
        if (amountCents <= 0) {
            throw new IllegalArgumentException("Transfer amount must be positive");
        }
        boolean debited = accountRepository.updateBalanceCents(connection, fromAccountId, -amountCents);
        if (!debited) {
            return false;
        }
        boolean credited = accountRepository.updateBalanceCents(connection, toAccountId, amountCents);
        return credited;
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
