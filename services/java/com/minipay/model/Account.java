package com.minipay.model;

import java.util.Objects;

/**
 * Immutable representation of a MiniPay settlement account.
 */
public final class Account {
    private final String id;
    private final String ownerId;
    private final String status;
    private final long balanceCents;

    public Account(String id, String ownerId, String status, long balanceCents) {
        this.id = Objects.requireNonNull(id, "id must not be null");
        this.ownerId = Objects.requireNonNull(ownerId, "ownerId must not be null");
        this.status = Objects.requireNonNull(status, "status must not be null");
        this.balanceCents = balanceCents;
    }

    public String getId() {
        return id;
    }

    public String getOwnerId() {
        return ownerId;
    }

    public String getStatus() {
        return status;
    }

    public long getBalanceCents() {
        return balanceCents;
    }

    public boolean isActive() {
        return "ACTIVE".equals(status);
    }
}
