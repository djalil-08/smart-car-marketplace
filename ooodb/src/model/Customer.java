package model;

import java.util.ArrayList;
import java.util.List;

public class Customer {
    private int customerId;
    private String firstName;
    private String lastName;
    private String phone;
    private String email;
    private String address;
    private List<Sale> purchases = new ArrayList<Sale>();

    public Customer() {}

    public Customer(int customerId, String firstName, String lastName,
                    String phone, String email, String address) {
        this.customerId = customerId;
        this.firstName = firstName;
        this.lastName = lastName;
        this.phone = phone;
        this.email = email;
        this.address = address;
    }

    public int getCustomerId() { return customerId; }
    public String getFullName() { return firstName + " " + lastName; }

    public void addPurchase(Sale sale) {
        purchases.add(sale);
    }
}
