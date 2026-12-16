package com.minipay.controller;

import com.minipay.model.Account;
import com.minipay.service.PaymentService;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.Map;
import java.util.Optional;

/**
 * HTTP-style controller delegating MiniPay settlement operations to {@link PaymentService}.
 */
public class PaymentController {
    private final PaymentService paymentService;

    public PaymentController(PaymentService paymentService) {
        this.paymentService = paymentService;
    }

    public Map<String, Object> getAccount(Connection connection, String accountId) throws SQLException {
        Optional<Account> account = paymentService.loadActiveAccount(connection, accountId);
        if (account.isEmpty()) {
            return Map.of("found", false, "accountId", accountId);
        }
        Account found = account.get();
        return Map.of(
            "found", true,
            "accountId", found.getId(),
            "status", found.getStatus(),
            "balanceCents", found.getBalanceCents()
        );
    }

    public Map<String, Object> postCapture(
        Connection connection,
        String accountId,
        long amountCents
    ) throws SQLException {
        boolean captured = paymentService.capturePayment(connection, accountId, amountCents);
        return Map.of("accountId", accountId, "captured", captured, "amountCents", amountCents);
    }

    public Map<String, Object> postRefund(
        Connection connection,
        String accountId,
        long amountCents
    ) throws SQLException {
        boolean refunded = paymentService.refundPayment(connection, accountId, amountCents);
        return Map.of("accountId", accountId, "refunded", refunded, "amountCents", amountCents);
    }

    public Map<String, Object> getAuditSummary(
        Connection connection,
        String accountId,
        int limit
    ) throws SQLException {
        String csv = paymentService.buildAuditSummary(connection, accountId, limit);
        return Map.of("accountId", accountId, "transactions", csv);
    }
}
