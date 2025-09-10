package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /pet/findByTags
 * Based on Swagger/OpenAPI specification
 */
public class FindpetsbytagsTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testFindpetsbytagsSuccess() {
        given()
        .when()
            .get("/pet/findByTags")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testFindpetsbytagsBadRequest() {
        given()
        .when()
            .get("/pet/findByTags")
        .then()
            .statusCode(400);
    }

    @Test
    public void testFindpetsbytagsMethodNotAllowed() {
        given()
        .when()
            .post("/pet/findByTags")
        .then()
            .statusCode(405);
    }
}
