package model;

import java.util.Date;

/** A sale of a vehicle TO a customer (FR3). */
public class Sale {
    private int      saleId;
    private Date     date;
    private double   amount;
    private Customer customer;
    private Vehicle  vehicle;
    private Employee employee;
    private String   paymentMethod;

    public Sale() {}

    public Sale(int saleId, double amount, Customer customer,
                Vehicle vehicle, Employee employee, String paymentMethod) {
        this.saleId       = saleId;
        this.date         = new Date();
        this.amount       = amount;
        this.customer     = customer;
        this.vehicle      = vehicle;
        this.employee     = employee;
        this.paymentMethod= paymentMethod;
        vehicle.setStatus("sold");              // automatic stock update (FR3)
        customer.addPurchase(this);             // maintain purchase history (FR1)
    }

    public double  getAmount()   { return amount; }
    public Date    getDate()     { return date; }
    public Customer getCustomer(){ return customer; }
    public Vehicle getVehicle()  { return vehicle; }

    @Override
    public String toString() {
        return String.format("Sale[%d] %s -> %s - %.2f DZD (%s)",
                saleId, vehicle.getBrand() + " " + vehicle.getModel(),
                customer.getFullName(), amount, paymentMethod);
    }
}
