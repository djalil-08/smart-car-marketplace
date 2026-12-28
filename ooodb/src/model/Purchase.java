package model;

import java.util.Date;

/** The showroom buying a vehicle FROM a supplier (FR4). */
public class Purchase {
    private int      purchaseId;
    private Date     date;
    private double   amount;
    private Supplier supplier;
    private Vehicle  vehicle;

    public Purchase() {}

    public Purchase(int purchaseId, double amount, Supplier supplier, Vehicle vehicle) {
        this.purchaseId = purchaseId;
        this.date       = new Date();
        this.amount     = amount;
        this.supplier   = supplier;
        this.vehicle    = vehicle;
    }

    public double getAmount()  { return amount; }
    public Vehicle getVehicle(){ return vehicle; }

    @Override
    public String toString() {
        return String.format("Purchase[%d] %s from %s - %.2f DZD",
                purchaseId, vehicle.getBrand() + " " + vehicle.getModel(),
                supplier.getName(), amount);
    }
}
